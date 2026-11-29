# Push-button (monostable) mode for the QS-Zigbee-ECC02 shutter module in ZHA

Turn on the hidden "bell push-button" mode (Polish: *przyciski dzwonkowe* / *podciągnięcie*) of the **QS-Zigbee-ECC02** roller shutter module (**TS130F**, manufacturer **`_TZ3210_ol1uhvza`**) in Home Assistant's ZHA integration.

## The problem

Out of the box the module expects a **rocker (bistable) switch** on S1/S2. If you wire **momentary push-buttons** instead, the shutter only moves while you hold the button down.

The firmware does support push-button mode: one press runs the shutter all the way, another press stops it. The setting lives in a manufacturer-specific attribute, **`0xF004` on the WindowCovering cluster (`0x0102`)**, which ZHA doesn't expose. Reading it always returns `None`, but writing it works.

This repo has a small custom quirk that exposes the attribute, so you can write it once from the Home Assistant UI.

| Value | Mode |
|---|---|
| `0` | Rocker / bistable (default) |
| `1` | Push-button / monostable |

## 1. Enable custom quirks

Add this to `configuration.yaml` (merge it with any `zha:` section you already have):

```yaml
zha:
  enable_quirks: true
  custom_quirks_path: /config/custom_zha_quirks
```

Then create the folder `/config/custom_zha_quirks`.

## 2. Add the quirk

Copy [`custom_zha_quirks/ts130f_ol1uhvza.py`](custom_zha_quirks/ts130f_ol1uhvza.py) into `/config/custom_zha_quirks/`.

The quirk works on both older and newer Home Assistant releases (it imports `CustomDevice` from wherever your zha-quirks version keeps it).

## 3. Restart and check the quirk is applied

Restart Home Assistant. Open the device under **Settings → Devices & services → ZHA → Devices**, expand **Zigbee info**, and check that **Quirk** reads:

```
ts130f_ol1uhvza.TuyaTS130F_ol1uhvza
```

If it shows a different quirk (or none), see [Troubleshooting](#troubleshooting).

## 4. Write the switch mode

1. On the device page, open the **⋮** menu and choose **Manage Zigbee device**.
2. Under **Clusters**, pick **CustomTuyaCoveringCluster**.
3. Under **Attributes**, pick **switch_type (id: 0xf004)**.
4. Enter **`1`** in **Value**, leave **Manufacturer code** empty, and click **Write attribute**.

Clicking **Read attribute** returns `None`. That's normal: the firmware doesn't report this attribute. Test it with the wall button instead: one short press should now run the shutter to the end.

The setting is stored on the module, so it survives restarts and power cuts. You only need to write it again after a factory reset.

### Alternative: write it with an action

If you prefer YAML, run this in **Developer tools → Actions** (the quirk from step 2 must still be installed):

```yaml
action: zha.set_zigbee_cluster_attribute
data:
  ieee: "xx:xx:xx:xx:xx:xx:xx:xx"   # from the device's Zigbee info
  endpoint_id: 1
  cluster_id: 258                   # 0x0102 WindowCovering
  cluster_type: in
  attribute: 61444                  # 0xF004 switch_type
  value: 1
```

## Bonus: calibrate the travel time

In the same cluster, set **calibration_time (0xf003)** to the shutter's full open-to-close time **in tenths of a second** (for example `220` for 22.0 s). The position slider in Home Assistant then matches where the shutter really is.

## Going back to rocker mode

Write `0` to `switch_type` the same way. To remove the quirk entirely, delete the file and restart Home Assistant.

## Troubleshooting

- **The quirk doesn't apply.** Your device's signature may differ slightly (other firmware versions can list different clusters). Compare **Zigbee info → Signature** with the `signature` block in the quirk: the manufacturer, model, endpoints and clusters must all match. Edit the quirk to match yours and restart.
- **Your manufacturer string is different** (another `_TZ3210_…`). Other TS130F variants may use the same attribute. Add your `("manufacturer", "TS130F")` pair to `MODELS_INFO` and try it; please open an issue saying whether it worked.
- **Errors in the log on startup.** Check **Settings → System → Logs** for `custom_zha_quirks`. An `ImportError` usually means a zha-quirks version this file doesn't know yet; please open an issue with the message and your Home Assistant version.

## Tested with

- QS-Zigbee-ECC02, TS130F, `_TZ3210_ol1uhvza`, in ZHA.

Reports for other firmware or Home Assistant versions are welcome.

## License

[MIT](LICENSE)
