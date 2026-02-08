import InspectionService.ServiceProtocol as proto
import json
import base64
import numpy as np
import cv2

from utils.TCPserver import TCPServer
from InspectionService.ServiceProtocol import Field
from InspectionService.ServiceProtocol import InspectionType
from InspectionService.ServiceProtocol import InspectionData
from InspectionService.ServiceProtocol import ErrorData
from InspectionService.ErrorCode import ERROR_CODE
from typing import List

class Service(TCPServer):

    def __init__(self, server_host="localhost", port=5000):
        super().__init__(port, server_host)

        self.inspection_data = InspectionData()
        self.error_data      = ErrorData()

    def init(self):
        super().setServerRespondCallback(self.request_callback)

    def request_callback(self, msg:str):
        try:
            cmd : dict = json.loads(msg)
            cmd_type = self.get_cmd_type(cmd)
            if cmd_type == InspectionType.INSPECT_REQ:
                self.send_inspection_data( self.inspection_data )

            elif cmd_type == InspectionType.DENSE_CHA_REQ:
                self.density_change_callback(cmd)
            
            elif cmd_type == InspectionType.DENSE_INIT_REQ:
                self.density_init_callback(cmd)
            
            elif cmd_type == InspectionType.ADJ_PLUNG_H:
                self._plunger_adjust_callback(cmd)
            
            elif cmd_type == InspectionType.ADJ_TUBE_H:
                self._tube_adjust_callback(cmd)

        except json.JSONDecodeError:
            pass

    def set_inspection_data(self, inspection_data:InspectionData, ref_image:np.ndarray=None):
        self.inspection_data = inspection_data

        if not ref_image is None: 
            _, image_encoded = cv2.imencode('.jpg', ref_image)
            image_base64 = base64.b64encode(image_encoded).decode('utf-8')
            self.inspection_data.ref_img = image_base64
    
    def set_error_data(self, code:int):
        _desc = ''
        _code = 0

        for code, desc in ERROR_CODE.items():
            if _code & code == code:
                _code = code
                _desc = desc
                break

        self.error_data.error_code = _code
        self.error_data.desc = _desc
        
    def get_cmd_type(self, cmd:dict):
        return cmd[Field.TYPE]

    def get_cmd_measurement_weight(self, cmd:dict):
        return cmd[Field.GOB_WEIGHT]
    
    def get_cmd_density(self, cmd:dict):
        return cmd[Field.GOB_DENSITY]

    def get_cmd_plunger_index(self, cmd:dict):
        return cmd[Field.NUM_PLUNG]

    def get_cmd_height_step(self, cmd:dict):
        return cmd[Field.STEP]
    
    def send_inspection_data(self, inspection_data:proto.InspectionData):
        msg = proto.create_json_inspection_msg(inspection_data, self.error_data)
        super().send(msg+'\n')
    
    def density_change_callback(self, cmd:dict):
        measurement_weight = self.get_cmd_measurement_weight(cmd)
        self.set_gob_density_callback(measurement_weight)
    
    def density_init_callback(self, cmd:dict):
        density = self.get_cmd_density(cmd)
        self.set_gob_initial_density(density)

    def _plunger_adjust_callback(self, cmd:dict):
        plunger_index = self.get_cmd_plunger_index(cmd)
        height_step   = self.get_cmd_height_step(cmd)
        self.plunger_adjust_callback(plunger_index=plunger_index, height_step=height_step)
    
    def _tube_adjust_callback(self, cmd:dict):
        height_step = self.get_cmd_height_step(cmd)
        self.tube_adjust_callback(height_step=height_step)
        
    def set_gob_density_callback(self, measurement_weight:List[float]):
        pass

    def set_gob_initial_density(self, densities:List[float]):
        pass

    def plunger_adjust_callback(self, plunger_index:int, height_step:float):
        pass

    def tube_adjust_callback(self, height_step:float):
        pass