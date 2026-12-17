# Chihiros Tageslicht

[Deutsch](README.md) · [Beta testing](docs/BETA_TESTING.md) · [Report an issue](https://github.com/vento909works/chihiros-tageslicht/issues/new/choose)

Unofficial Home Assistant integration for Chihiros RGB aquarium lights, with a
bundled Bluetooth driver and responsive dashboard card. No separate Chihiros
integration or third-party dashboard card is required.

**Beta 0.1.0-beta.3:** 28 automated tests pass. Initial real-system tests with a
Universal RGB Nano 30 on Home Assistant OS 2026.11.3 also passed: setup, real
Bluetooth commands, manual/off modes, automatic day and fade phases, and recovery
after a Home Assistant restart. A ten-second lamp power interruption was tested
in manual mode and before an automatic start; the user confirmed visible light
again. Longer power interruptions, out-of-range Bluetooth recovery and long-term
operation remain unverified. See the
[test report](docs/TESTING.md) for scope and limits. The previous YAML controller
and this integration are different implementations.

[![Open in Home Assistant](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=vento909works&repository=chihiros-tageslicht&category=integration)

![Previous Home Assistant aquarium dashboard](docs/images/home-assistant-steuerung.png)

The screenshot shows the previous working YAML dashboard used as the design
reference. The bundled card has its own appearance. This screenshot is not
evidence of a hardware test of the new integration.

## Features

- Direct Bluetooth control, without a cloud service during operation.
- Automatic schedule, manual RGB control and off mode.
- Start time, total lighting duration in 30-minute steps, sunrise and sunset.
- Red, green, blue and overall brightness, each 0–100%.
- Daily curve, responsive layout and last successfully transmitted command.
- Stored settings and retries after Bluetooth errors.
- Separate settings for each configured lamp.

## Compatibility and limitations

Requires Home Assistant 2025.12.1 or later and working Home Assistant Bluetooth,
locally or through a connectable Bluetooth proxy. Internet access is needed for
initial Python dependency installation. Close the manufacturer's app while Home
Assistant controls the light.

Primary target: **Chihiros Universal RGB Nano 30**, Bluetooth names `DYUR…`.
Other recognised RGB-only profiles are unverified. Separate white channels,
white-only lamps and other Chihiros devices are not offered by this version.

Home Assistant calculates the schedule and must stay running. The integration
does not upload an autonomous schedule to the lamp. If Home Assistant stops,
the lamp may retain its last brightness. The driver synchronises the clock on
each new Bluetooth connection. Unchanged output is refreshed at least every
five minutes when the connection succeeds. Displayed sent values describe a
successful driver command, not measured light output.

## Install

1. Make a full Home Assistant backup and keep the encryption key separately.
2. Use the button above, confirm adding the custom repository if needed, then
   install it. For older HACS installations use the [compatible HACS link](https://my.home-assistant.io/redirect/hacs_repository/?owner=vento909works&repository=chihiros-tageslicht&category=integration).
3. Restart Home Assistant.
4. If migrating an existing controller, disable its automation and its Chihiros
   integration entry for this lamp. Keep them for rollback; do not delete them.
5. Add **Chihiros Tageslicht** under Settings → Devices & services, then select
   the lamp. Daily control starts disabled; set values before enabling it.

For manual installation, extract the release ZIP and copy the complete
`custom_components/chihiros_daylight` folder into `/config/custom_components/`,
including `vendor`, `frontend` and license files. Then follow steps 3–5.

The [catalog application](https://github.com/hacs/default/pull/16509) is pending;
public Marketplace search inclusion has not been approved.

## Add the dashboard card

Add this JavaScript module under Settings → Dashboards → Resources (enable
advanced mode in your profile if necessary):

```text
/chihiros_daylight/chihiros-daylight-card.js?v=0.1.0-beta.3
```

Reload the dashboard and select the Chihiros Tageslicht card. Choose the status
sensor created by the integration. For a manual card:

```yaml
type: custom:chihiros-daylight-card
entity: sensor.YOUR_DAYLIGHT_STATUS
title: Chihiros RGB
```

Use the actual entity ID shown on the device page. The card finds the associated
controls from this sensor. No additional card package is required.

## Operation and rollback

Enable daily control to let the integration send commands. Disabling it releases
the connection but does not turn the lamp off. To switch the light off, choose
Off while daily control is enabled.

Total lighting duration includes both fades. Example: 15:00 start, 7 hours total,
30-minute fades → full daylight from 15:30 to 21:30, off at 22:00. Schedules use
Home Assistant's local timezone and can cross midnight.

For rollback, disable this integration's daily control and its integration entry,
then re-enable the previous Chihiros entry and automation. Never run both
controllers for the same lamp. Restore the full backup if necessary; this also
rolls back other changes made since the backup. Removing this integration entry
deletes its saved settings; updating only its files does not.

## Feedback and license

Use the [beta test guide](docs/BETA_TESTING.md) and GitHub issue templates to report
your model, versions and results. Remove addresses, credentials and other private
data from logs or screenshots before posting.

MIT. The unchanged Bluetooth runtime from **TheMicDiet/chihiros-led-control** is
included with its MIT notice. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
This independent community project is not made or officially supported by
Chihiros, Home Assistant or the Open Home Foundation.

## Profiles (beta.3)

The mode menu contains Off, My daily schedule (Mein Tagesplan), Full power (Vollgas), and user profiles. Create, rename and delete up to 20 profiles inside the menu. Choose scheduled or continuous light when creating a profile. Settings are automatically saved to the active profile; Off does not overwrite it. Existing settings migrate on update; Bluetooth ownership remains unchanged. Profile persistence and independent settings have automated coverage. Hardware tests documented for beta.2 do not constitute a hardware test of beta.3.
