/* Chihiros Tageslicht card. MIT. No CDN, framework or additional custom cards. */
const MODE_LABELS = {off: 'Aus', automatic: 'Automatik', manual: 'Manuell'};
const PHASE_LABELS = {disabled: 'Steuerung deaktiviert', off: 'Aus', automatic: 'Automatik', manual: 'Manuell', night: 'Nacht', sunrise: 'Sonnenaufgang', day: 'Tag', sunset: 'Sonnenuntergang'};
const COLORS = ['#ef5350', '#66bb6a', '#42a5f5'];
const clock = value => {
  const mins = ((Math.round(value) % 1440) + 1440) % 1440;
  return String(Math.floor(mins / 60)).padStart(2, '0') + ':' + String(mins % 60).padStart(2, '0');
};
const durationText = hours => {
  const mins = Math.round(hours * 60);
  return `${Math.floor(mins / 60)} h${mins % 60 ? ' 30 min' : ''}`;
};
function curve(settings, minute) {
  const [h, m] = settings.start.split(':').map(Number);
  const start = h * 60 + m, duration = settings.duration * 60;
  const elapsed = (minute - start + 1440) % 1440;
  const rise = Math.min(settings.sunrise, duration / 2), fall = Math.min(settings.sunset, duration / 2);
  return elapsed >= duration ? 0 : Math.min(1, rise ? elapsed / rise : 1, fall ? (duration - elapsed) / fall : 1);
}
function chart(settings, minute) {
  const [h, m] = settings.start.split(':').map(Number), start = h * 60 + m;
  const duration = settings.duration * 60;
  const boundaries = [start, start + Math.min(settings.sunrise, duration / 2), start + duration - Math.min(settings.sunset, duration / 2), start + duration];
  const times = [...new Set([0, 1440, ...boundaries.flatMap(t => [-0.001, 0, 0.001].map(e => ((t + e) % 1440 + 1440) % 1440))])].sort((a, b) => a - b);
  const x = t => 32 + t / 1440 * 560, y = p => 136 - p * 1.05;
  let svg = [0, 25, 50, 75, 100].map(p => `<line x1="32" x2="592" y1="${y(p)}" y2="${y(p)}" stroke="currentColor" opacity=".15"/><text x="24" y="${y(p) + 3}" text-anchor="end">${p}</text>`).join('');
  ['red', 'green', 'blue'].forEach((key, index) => {
    const points = times.map(t => `${x(t).toFixed(2)},${y(settings[key] * settings.brightness / 100 * curve(settings, t)).toFixed(2)}`).join(' ');
    svg += `<polyline points="${points}" fill="none" stroke="${COLORS[index]}" stroke-width="2.5" stroke-dasharray="${['', '7 3', '2 4'][index]}"/>`;
  });
  [0, 360, 720, 1080, 1440].forEach(t => { svg += `<text x="${x(t)}" y="157" text-anchor="middle">${clock(t)}</text>`; });
  svg += `<line x1="${x(minute)}" x2="${x(minute)}" y1="24" y2="136" stroke="#ffb74d"/>`;
  return {svg, times: boundaries.map(clock)};
}

class ChihirosDaylightCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({mode: 'open'});
    this._pending = new Set();
  }
  static getStubConfig(hass) {
    return {entity: Object.values(hass.states).find(s => s.attributes.chihiros_daylight)?.entity_id || ''};
  }
  static getConfigElement() { return document.createElement('chihiros-daylight-card-editor'); }
  setConfig(config) {
    if (!config.entity) throw new Error('Bitte den Statussensor von Chihiros Tageslicht auswählen.');
    this._config = {...config};
    this._signature = '';
    this._build();
    if (this._hass) this._update();
  }
  set hass(value) { this._hass = value; this._update(); }
  getCardSize() { return 9; }
  getGridOptions() { return {columns: 24, min_columns: 6, rows: 'auto'}; }
  connectedCallback() {
    if (!this._timer) this._timer = setInterval(() => { this._signature = ''; this._update(); }, 60000);
  }
  disconnectedCallback() { clearInterval(this._timer); this._timer = null; }
  _build() {
    const root = this.shadowRoot;
    root.innerHTML = `<style>
      :host{display:block;container-type:inline-size;color:var(--primary-text-color);font-family:var(--paper-font-body1_-_font-family, sans-serif)}
      *{box-sizing:border-box}ha-card{display:block;padding:18px;border-radius:var(--ha-card-border-radius,12px);background:var(--ha-card-background,var(--card-background-color,#fff))}
      h2{margin:0 0 16px;font-size:23px;font-weight:500}h3{margin:0 0 12px;font-size:18px}.top{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-bottom:16px}
      .ownership{display:flex;align-items:center;gap:8px;cursor:pointer;min-height:44px;font-size:14px}.ownership input{width:22px;height:22px;accent-color:var(--primary-color,#03a9f4)}
      select,input,button{font:inherit;color:inherit}select,input[type=time],input[type=number]{background:var(--secondary-background-color,#f3f4f6);border:1px solid var(--divider-color,#ddd);border-radius:8px;min-height:44px;padding:8px}
      select{flex:1;min-width:130px}button{border:0;border-radius:8px;background:var(--secondary-background-color,#f3f4f6);min-width:44px;min-height:44px;font-size:24px;cursor:pointer;touch-action:manipulation}
      button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--primary-color,#03a9f4);outline-offset:2px}button:disabled{opacity:.35;cursor:default}
      .layout{display:grid;grid-template-columns:1fr 1fr;gap:22px}.row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;align-items:center;min-height:54px}.label{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:14px}
      .stepper{display:flex;align-items:center;gap:4px}.stepper output{min-width:88px;text-align:center;font-size:14px;font-weight:500}.channels{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}
      .channel{background:var(--secondary-background-color,#f5f5f5);border-radius:12px;padding:12px;min-width:0}.channel label{display:block;margin-bottom:10px;font-size:15px}.channel input{width:55px;min-width:0;text-align:center;padding:4px;border:0;background:transparent;-moz-appearance:textfield}.channel input::-webkit-inner-spin-button{-webkit-appearance:none}.channel .stepper{justify-content:space-between}.channel button{background:var(--ha-card-background,var(--card-background-color,#fff))}
      .ramp{display:flex;align-items:center;gap:8px}.ramp input{width:64px;text-align:center}.ramp span{font-size:12px;color:var(--secondary-text-color)}
      svg{display:block;width:100%;margin-bottom:4px;color:var(--secondary-text-color,#777)}svg text{font:11px sans-serif;fill:currentColor}.times{display:flex;justify-content:space-between;gap:4px;font-size:12px;color:var(--secondary-text-color,#777);margin-bottom:20px}.times span:last-child{text-align:right}
      .sent{margin-top:20px;font-size:14px;line-height:1.6}.sent h3{margin-bottom:8px}.values{display:flex;gap:16px;flex-wrap:wrap;font-size:18px}.subtle{font-size:12px;color:var(--secondary-text-color,#777)}.error{color:var(--error-color,#d32f2f);font-size:14px;margin:10px 0}.notice{font-size:13px;color:var(--secondary-text-color,#777);margin-top:10px}[hidden]{display:none!important}
      @media(max-width:620px){.layout{grid-template-columns:1fr;gap:20px}ha-card{padding:16px}.channels{gap:10px}h2{font-size:21px}.channel{padding:10px}.stepper output{min-width:82px}}
      @container(max-width:620px){.layout{grid-template-columns:1fr;gap:20px}}
      #mode{flex:1;text-align:left;padding:10px 14px;font-size:16px}#mode::after{content:' ▾';float:right}
      dialog{color:var(--primary-text-color);background:var(--card-background-color,#fff);border:1px solid var(--divider-color,#ddd);border-radius:12px;padding:12px;width:380px;max-width:calc(100vw - 32px);max-height:calc(100dvh - 40px);font:14px sans-serif}dialog::backdrop{background:#0005}
      dialog button{font-size:15px;padding:10px;min-height:44px;background:transparent}dialog .profile-row{display:flex;align-items:center}dialog .profile-pick{flex:1;min-width:0;overflow-wrap:anywhere;text-align:left}dialog .wide{width:100%;text-align:left}dialog label{display:block;margin:12px 0 6px}dialog input,dialog select{width:100%;padding:12px;font:16px sans-serif;color:inherit;background:var(--secondary-background-color);border:1px solid var(--divider-color);border-radius:6px;min-height:44px}dialog .profile-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:12px}dialog .add-profile{color:var(--primary-color,#03a9f4)}
    </style><ha-card>
      <h2 id="title"></h2><div id="missing" class="error" hidden>Statussensor nicht gefunden. Bitte die Integration einrichten und den richtigen Sensor auswählen.</div>
      <div id="body"><div class="top"><label class="ownership"><input id="enabled" type="checkbox">Tagessteuerung aktiv</label><button id="mode" aria-label="Betriebsart" aria-haspopup="dialog"></button></div><dialog id="profiles" aria-label="Betriebsart und Profile"></dialog>
      <div class="layout"><section><h3>Tagesverlauf</h3><svg id="chart" viewBox="0 0 624 168" role="img" aria-label="Geplanter Tagesverlauf der drei Farbkanäle"></svg><div class="times">${['Beginn','Tag','Abdimmen','Nacht'].map((name,i)=>`<span><b id="time${i}"></b><br>${name}</span>`).join('')}</div>
      <h3>Tagesrhythmus</h3><div class="row"><label class="label" for="start">Lichtbeginn</label><input id="start" type="time" step="60" aria-label="Lichtbeginn"></div>
      <div class="row"><span class="label">Lichtdauer gesamt</span><div class="stepper"><button data-key="duration" data-delta="-0.5" aria-label="Lichtdauer um 30 Minuten verkürzen">−</button><output id="duration" aria-live="polite"></output><button data-key="duration" data-delta="0.5" aria-label="Lichtdauer um 30 Minuten verlängern">+</button></div></div>
      ${[['sunrise','Sonnenaufgang'],['sunset','Sonnenuntergang']].map(([key,name])=>`<div class="row"><label class="label" for="${key}">${name}</label><div class="ramp"><input id="${key}" type="number" min="0" max="180" step="1" aria-label="${name} in Minuten"><span>min</span></div></div>`).join('')}
      </section><section><h3>Farbe &amp; Helligkeit</h3><div class="channels">${[['red','Rot'],['green','Grün'],['blue','Blau'],['brightness','Gesamt']].map(([key,name],i)=>`<div class="channel"><label for="${key}"><span style="color:${COLORS[i]||'#ffb300'}">●</span> ${name}</label><div class="stepper"><button data-key="${key}" data-delta="-1" aria-label="${name} verringern">−</button><input id="${key}" type="number" min="0" max="100" step="1" aria-label="${name} in Prozent"><button data-key="${key}" data-delta="1" aria-label="${name} erhöhen">+</button></div></div>`).join('')}</div>
      <div class="sent"><h3>Aktuell an die Lampe gesendet</h3><div id="sent" class="values"></div><div id="lastSent" class="subtle"></div><div id="phase" class="subtle"></div></div></section></div>
      <div id="error" class="error" role="alert" hidden></div><div id="disabledNote" class="notice" hidden>Steuerung deaktiviert. Die Lampe behält ihren letzten Zustand. Zum Ausschalten „Aus“ bei aktiver Tagessteuerung wählen.</div></div></ha-card>`;
    root.querySelector('#enabled').addEventListener('change', e => this._write('enabled', e.target.checked));
    root.querySelector('#mode').addEventListener('click', () => this._profileMenu());
    root.querySelector('#start').addEventListener('change', e => { if(e.target.value) this._write('start', e.target.value + ':00'); });
    for (const key of ['sunrise','sunset','red','green','blue','brightness']) {
      root.querySelector('#'+key).addEventListener('change', e => {
        if(e.target.value !== '' && e.target.checkValidity()) this._write(key, Number(e.target.value));
        else {this._signature='';this._update();}
      });
    }
    root.querySelectorAll('button[data-key]').forEach(button => button.addEventListener('click', () => {
      const key = button.dataset.key, state = this._state?.attributes.settings;
      if(state) this._write(key, Number(state[key]) + Number(button.dataset.delta));
    }));
  }
  _node(tag, text, parent) {
    const node=document.createElement(tag);if(text!==undefined) node.textContent=text;if(parent)parent.append(node);return node;
  }
  _profileButton(text,parent,fn,label) {
    const button=this._node('button',text,parent);button.type='button';if(label){button.setAttribute('aria-label',label);button.title=label;}button.addEventListener('click',fn);return button;
  }
  _profileDialog() {
    const dialog=this.shadowRoot.querySelector('#profiles');dialog.replaceChildren();if(!dialog.open)dialog.showModal();return dialog;
  }
  _profileMenu() {
    const dialog=this._profileDialog();
    this._profileButton('Aus',dialog,async()=>{if(this._profileBusy)return;await this._write('mode','off');if(!this._localError)dialog.close();}).className='wide';
    for(const [name,profile] of Object.entries(this._state?.attributes.profiles||{})) {
      const row=this._node('div',undefined,dialog);row.className='profile-row';
      this._profileButton(name,row,async()=>{await this._write('mode','profile:'+name);if(!this._localError)dialog.close();},'Profil '+name+' laden').className='profile-pick';
      this._profileButton('✎',row,()=>this._profileForm(name,profile),'Profil '+name+' umbenennen');
      this._profileButton('×',row,()=>this._deleteProfile(name),'Profil '+name+' löschen');
    }
    this._profileButton('+ Neues Profil',dialog,()=>this._profileForm(),'Neues Profil hinzufügen').className='wide add-profile';
    this._profileButton('Schließen',dialog,()=>dialog.close()).className='wide';
  }
  _profileForm(name,profile) {
    const dialog=this._profileDialog();this._node('h3',name?'Profil umbenennen':'Neues Profil',dialog);
    const label=this._node('label','Profilname',dialog);label.htmlFor='profile-name';const input=this._node('input',undefined,dialog);input.id='profile-name';input.maxLength=40;input.value=name||'';
    let mode;
    if(!name){const label=this._node('label','Steuerung',dialog);label.htmlFor='profile-kind';mode=this._node('select',undefined,dialog);mode.id='profile-kind';for(const [v,t] of [['automatic','Tagesplan'],['manual','Dauerlicht']]){const o=this._node('option',t,mode);o.value=v;}mode.value=this._state.attributes.settings.mode==='manual'?'manual':'automatic';this._node('p','Speichert die aktuellen Zeiten, Farben und die Helligkeit. Änderungen werden danach automatisch in diesem Profil gespeichert.',dialog);}
    const error=this._node('p','',dialog);error.className='error';error.setAttribute('role','alert');const actions=this._node('div',undefined,dialog);actions.className='profile-actions';
    this._profileButton('Abbrechen',actions,()=>this._profileMenu());
    const save=this._profileButton(name?'Umbenennen':'Speichern',actions,()=>this._profileAction(name?'rename_profile':'save_profile',name?{name,new_name:input.value.trim()}:{name:input.value.trim(),mode:mode.value},error));
    input.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();save.click();}});input.focus();input.select();
  }
  _deleteProfile(name) {
    const dialog=this._profileDialog();this._node('h3','Profil löschen?',dialog);this._node('p','„'+name+'“ löschen? Ein aktives Profil wird ausgeschaltet.',dialog);const error=this._node('p','',dialog);error.className='error';error.setAttribute('role','alert');const actions=this._node('div',undefined,dialog);actions.className='profile-actions';this._profileButton('Abbrechen',actions,()=>this._profileMenu());this._profileButton('Löschen',actions,()=>this._profileAction('delete_profile',{name},error));
  }
  async _profileAction(service,args,error) {
    if(this._profileBusy)return;
    if(this._pending.size){error.textContent='Bitte warten, bis die letzte Änderung gespeichert wurde.';return;}
    this._profileBusy=true;error.textContent='';
    try {await this._hass.callService('chihiros_daylight',service,{controller_id:this._state.attributes.controller_id,...args});this.shadowRoot.querySelector('#profiles').close();}
    catch(e){error.textContent=e.message||String(e);}
    finally{this._profileBusy=false;}
  }
  async _write(key, value) {
    const entity = this._state?.attributes.entities?.[key];
    if (!entity || this._pending.has(key)) return;
    const domain = entity.split('.')[0];
    const data = {entity_id: entity};
    let service;
    if(domain==='number') {service='set_value';data.value=value;}
    else if(domain==='time') {service='set_value';data.time=value;}
    else if(domain==='select') {service='select_option';data.option=value;}
    else {service=value?'turn_on':'turn_off';}
    this._pending.add(key);
    this._localError = '';
    try { await this._hass.callService(domain, service, data); }
    catch(error) { this._localError = error.message || 'Die Änderung konnte nicht gespeichert werden.'; }
    finally {this._pending.delete(key);this._signature='';this._update();}
  }
  _update() {
    if(!this._hass || !this._config || !this.shadowRoot.querySelector('#body')) return;
    const root=this.shadowRoot, state=this._hass.states[this._config.entity];
    root.querySelector('#title').textContent=this._config.title || 'Chihiros · Tageslicht';
    const valid=!!state?.attributes.chihiros_daylight;
    root.querySelector('#missing').hidden=valid;
    root.querySelector('#body').hidden=!valid;
    if(!valid) return;
    this._state=state;
    const signature=JSON.stringify(state.attributes)+this._localError;
    if(signature===this._signature) return;
    this._signature=signature;
    const a=state.attributes, s=a.settings;
    root.querySelector('#mode').textContent=a.active_profile || 'Aus';
    for(const key of ['start','sunrise','sunset','red','green','blue','brightness']) {
      const input=root.querySelector('#'+key);
      if(root.activeElement!==input) input.value=key==='start'?s.start.slice(0,5):s[key];
    }
    root.querySelector('#enabled').checked=s.enabled;
    root.querySelector('#duration').textContent=durationText(s.duration);
    root.querySelectorAll('button[data-key]').forEach(button=>{
      const key=button.dataset.key, next=Number(s[key])+Number(button.dataset.delta);
      button.disabled=this._pending.has(key)||next<(key==='duration'?1:0)||next>(key==='duration'?20:100);
    });
    // At most a few curve vertices per channel; unrelated HA entities do not redraw it.
    const zone=this._hass.config.time_zone;
    const parts=new Intl.DateTimeFormat('en-GB',{timeZone:zone,hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date());
    const now=Number(parts.find(p=>p.type==='hour').value)*60+Number(parts.find(p=>p.type==='minute').value);
    const result=chart(s,now);
    root.querySelector('#chart').innerHTML=result.svg;
    result.times.forEach((value,i)=>{root.querySelector('#time'+i).textContent=value;});
    const sent=root.querySelector('#sent');sent.replaceChildren();
    if(a.sent_rgb) a.sent_rgb.forEach((value,i)=>{const span=document.createElement('span');span.style.color=COLORS[i];span.textContent=['R ','G ','B '][i]+Math.round(value/255*100)+' %';sent.append(span);});
    else sent.textContent='Noch kein Befehl gesendet';
    root.querySelector('#lastSent').textContent=a.last_sent?'Letzter erfolgreicher Befehl: '+new Date(a.last_sent).toLocaleTimeString(this._hass.language,{timeZone:zone,hour:'2-digit',minute:'2-digit'}):'';
    root.querySelector('#phase').textContent=PHASE_LABELS[state.state]||state.state;
    const error=this._localError||(a.last_error==='target_unavailable'?'Bluetooth: Lampe derzeit nicht erreichbar. Erneuter Versuch erfolgt automatisch.':a.last_error?'Bluetooth-Befehl fehlgeschlagen. Letzte erfolgreiche Werte bleiben angezeigt.':'');
    root.querySelector('#error').textContent=error;root.querySelector('#error').hidden=!error;
    root.querySelector('#disabledNote').hidden=s.enabled;
  }
}

class ChihirosDaylightEditor extends HTMLElement {
  setConfig(config) {this._config=config;this._render();}
  set hass(hass) {this._hass=hass;this._render();}
  _render() {
    if(!this._config||!this._hass) return;
    if(!this.shadowRoot) this.attachShadow({mode:'open'});
    if(this.shadowRoot.activeElement) return;
    const root=this.shadowRoot;
    root.innerHTML='<style>label{display:block;margin:12px 0;font:14px sans-serif}select,input{display:block;box-sizing:border-box;width:100%;padding:12px;margin:6px 0;font:inherit;color:var(--primary-text-color);background:var(--card-background-color);border:1px solid var(--divider-color);border-radius:8px}</style><label>Statussensor<select id="entity"></select></label><label>Titel<input id="title"></label>';
    const select=root.querySelector('#entity');
    for(const state of Object.values(this._hass.states).filter(s=>s.attributes.chihiros_daylight)) {
      const option=document.createElement('option');option.value=state.entity_id;option.textContent=state.attributes.friendly_name||state.entity_id;select.append(option);
    }
    select.value=this._config.entity||'';
    root.querySelector('#title').value=this._config.title||'';
    for(const key of ['entity','title']) root.querySelector('#'+key).addEventListener('change',e=>{
      this._config={...this._config,[key]:e.target.value};
      this.dispatchEvent(new CustomEvent('config-changed',{detail:{config:this._config},bubbles:true,composed:true}));
    });
  }
}
if(!customElements.get('chihiros-daylight-card')) customElements.define('chihiros-daylight-card',ChihirosDaylightCard);
if(!customElements.get('chihiros-daylight-card-editor')) customElements.define('chihiros-daylight-card-editor',ChihirosDaylightEditor);
window.customCards=window.customCards||[];
if(!window.customCards.some(card=>card.type==='chihiros-daylight-card')) window.customCards.push({type:'chihiros-daylight-card',name:'Chihiros Tageslicht',description:'RGB, Tagesrhythmus und halbstündige Lichtdauer',preview:true});
