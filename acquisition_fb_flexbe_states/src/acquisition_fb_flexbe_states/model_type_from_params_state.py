#!/usr/bin/env python
# Added 2026-12-02: model type (feet that carry the GRF, IMU set) from the model selected in rqt_acquisition.
import rospy
import traceback
from flexbe_core import EventState, Logger


class ModelTypeFromParamsState(EventState):
    '''
    Reads the model type that rqt_acquisition derived from the selected .osim
    (see acquisition_of_raw_data/config/model_types.yaml) and applies it:
    sets the ID GRF bodies, the insole placement inputs and the IK IMU observation order,
    and passes feet and IMU list on as userdata.

    -- source_ns        string  namespace holding model_type, foot_left_name, foot_right_name,
                                imu_yaml_file, imu_list (default /rqt_acquisition)

    #> foot_left_name   string  body that gets the left insole GRF (calcn_l or foot_l)
    #> foot_right_name  string  body that gets the right insole GRF (calcn_r or foot_r)
    #> imu_list         list    IMU names, in IK observation order

    <= continue                 params applied
    <= failed                   model type unknown or params missing
    '''

    def __init__(self, source_ns="/rqt_acquisition"):
        super(ModelTypeFromParamsState, self).__init__(outcomes=['continue', 'failed'],
                                                       output_keys=['foot_left_name', 'foot_right_name', 'imu_list'])
        self._ns = source_ns.rstrip("/")
        self._return_code = None

    def execute(self, userdata):
        return self._return_code

    def on_enter(self, userdata):
        self._return_code = 'failed'
        try:
            p = {k: rospy.get_param(f"{self._ns}/{k}", None)
                 for k in ("model_type", "foot_left_name", "foot_right_name", "imu_yaml_file", "imu_list")}
            missing = [k for k, v in p.items() if not v]
            if missing:
                Logger.logerr(f"[ModelTypeFromParams] {self._ns} has no {missing}: select a model of a known type "
                              f"(see acquisition_of_raw_data/config/model_types.yaml) in rqt_acquisition")
                return
            imu_list = list(p["imu_list"])
            rospy.set_param("/id_node/grf_left_apply_to_body", p["foot_left_name"])
            rospy.set_param("/id_node/grf_right_apply_to_body", p["foot_right_name"])
            rospy.set_param("/insole_placement/imu_yaml_file", p["imu_yaml_file"])
            rospy.set_param("/insole_placement/imu_list", imu_list)
            rospy.set_param("/ik/imu_observation_order", imu_list)
            userdata.foot_left_name = p["foot_left_name"]
            userdata.foot_right_name = p["foot_right_name"]
            userdata.imu_list = imu_list
            Logger.loginfo(f"[ModelTypeFromParams] {p['model_type']}: feet {p['foot_left_name']}/{p['foot_right_name']}, "
                           f"IMUs {p['imu_yaml_file']} {imu_list}")
            self._return_code = 'continue'
        except Exception as e:
            Logger.logerr(f"[ModelTypeFromParams] {e!r}")
            traceback.print_exc()
