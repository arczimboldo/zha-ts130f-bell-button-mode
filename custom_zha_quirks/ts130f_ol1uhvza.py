"""Custom ZHA quirk for the QS-Zigbee-ECC02 shutter module (TS130F, _TZ3210_ol1uhvza).

Exposes the hidden Tuya attribute 0xF004 on the WindowCovering cluster, which
switches the wall-switch inputs (S1/S2) between rocker and push-button mode.
The firmware accepts writes to it but always answers reads with None.
"""

from typing import Final

from zigpy.profiles import zgp, zha
import zigpy.types as t
from zigpy.zcl.clusters.closures import WindowCovering
from zigpy.zcl.clusters.general import Basic, GreenPowerProxy, Groups, Ota, Scenes, Time
from zigpy.zcl.foundation import ZCLAttributeDef

from zhaquirks.const import (
    DEVICE_TYPE,
    ENDPOINTS,
    INPUT_CLUSTERS,
    MODELS_INFO,
    OUTPUT_CLUSTERS,
    PROFILE_ID,
)
from zhaquirks.tuya.ts130f import TuyaCoveringCluster

try:  # newer zha-quirks moved v1 quirks here
    from zhaquirks.legacy import CustomDevice
except ImportError:  # older Home Assistant releases
    from zigpy.quirks import CustomDevice


class SwitchType(t.enum8):
    """How the module reads the wall switch wired to S1/S2."""

    Rocker = 0x00  # bistable: the motor runs only while the contact is closed
    PushButton = 0x01  # monostable: one press runs to the end, another press stops


class CustomTuyaCoveringCluster(TuyaCoveringCluster):
    """TuyaCoveringCluster plus the hidden switch_type attribute (0xF004)."""

    class AttributeDefs(TuyaCoveringCluster.AttributeDefs):
        switch_type: Final = ZCLAttributeDef(id=0xF004, type=SwitchType)


ENDPOINT_242 = {
    PROFILE_ID: zgp.PROFILE_ID,
    DEVICE_TYPE: zgp.DeviceType.PROXY_BASIC,
    INPUT_CLUSTERS: [],
    OUTPUT_CLUSTERS: [GreenPowerProxy.cluster_id],
}


class TuyaTS130F_ol1uhvza(CustomDevice):
    """QS-Zigbee-ECC02 / TS130F (_TZ3210_ol1uhvza)."""

    signature = {
        MODELS_INFO: [("_TZ3210_ol1uhvza", "TS130F")],
        ENDPOINTS: {
            1: {
                PROFILE_ID: zha.PROFILE_ID,
                DEVICE_TYPE: zha.DeviceType.WINDOW_COVERING_DEVICE,
                INPUT_CLUSTERS: [
                    Basic.cluster_id,
                    Groups.cluster_id,
                    Scenes.cluster_id,
                    WindowCovering.cluster_id,
                ],
                OUTPUT_CLUSTERS: [Time.cluster_id, Ota.cluster_id],
            },
            242: ENDPOINT_242,
        },
    }

    replacement = {
        ENDPOINTS: {
            1: {
                PROFILE_ID: zha.PROFILE_ID,
                DEVICE_TYPE: zha.DeviceType.WINDOW_COVERING_DEVICE,
                INPUT_CLUSTERS: [
                    Basic.cluster_id,
                    Groups.cluster_id,
                    Scenes.cluster_id,
                    CustomTuyaCoveringCluster,
                ],
                OUTPUT_CLUSTERS: [Time.cluster_id, Ota.cluster_id],
            },
            242: ENDPOINT_242,
        },
    }
