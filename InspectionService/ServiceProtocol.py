import json

from dataclasses import dataclass
from InspectionService.ErrorCode import ERROR_CODE

@dataclass(frozen=True)
class Field:
    TYPE                : str = "type"
    GOB_MASS_OUT        : str = "gob_mass_out"
    GOB_VOLUME_OUT      : str = "gob_volume_out"
    GOB_LENGTH_OUT      : str = "gob_length_out"
    GOB_DIAMETER_OUT    : str = "gob_diameter_out"
    GOB_DIAMETERS_LAYER : str = "gob_diameters_layer"
    REF_ROI_PARAM       : str = "ref_roi_param"
    REF_IMG             : str = "ref_img"
    GOB_DENSITY         : str = "density"
    GOB_WEIGHT          : str = "weights"
    TEMPS_OUT           : str = "temps_out"
    TEMP_TREND_OUT      : str = "temp_trend_out"
    DROP_ANGLE          : str = "drop_angle"
    ERROR_CODE          : str = "error_code"
    DESCRIPT            : str = "description"
    NUM_PLUNG           : str = "plunger_index"
    STEP                : str = "adjust_step"

class InspectionData:
    def __init__(self):
        self.gob_mass_out       : list = []
        self.gob_volume_out     : list = []
        self.gob_length_out     : list = []
        self.gob_diameter_out   : list = []
        self.gob_diameter_layer : list = []
        self.ref_roi_param      : list = []
        self.ref_img            : str  = ""
        self.densities          : list = []
        self.temps_out          : list = []
        self.temp_trend_out     : list = []
        self.drop_angle         : list = []

class ErrorData:
    def __init__(self):
        self.error_code : int = 0
        self.desc       : str = ""

@dataclass
class InspectionType:
    INSPECT_REQ        : int  = 0
    DENSE_CHA_REQ      : int  = 1
    INIT_REQ           : int  = 2
    DENSE_INIT_REQ     : int  = 3
    ERROR_REQ          : int  = 4
    ADJ_TUBE_H         : int  = 5
    ADJ_PLUNG_H        : int  = 6

def create_null_inspection_msg() -> dict:
    msg = dict()
    msg[Field.TYPE]                = 0
    msg[Field.GOB_MASS_OUT]        = [[]]
    msg[Field.GOB_VOLUME_OUT]      = [[]]
    msg[Field.GOB_LENGTH_OUT]      = [[]]
    msg[Field.GOB_DIAMETER_OUT]    = [[]]
    msg[Field.GOB_DIAMETERS_LAYER] = [[]]
    msg[Field.REF_ROI_PARAM]       = [[]]
    msg[Field.REF_IMG]             = None
    msg[Field.GOB_DENSITY]         = []
    msg[Field.TEMPS_OUT]           = []
    msg[Field.TEMP_TREND_OUT]      = []
    msg[Field.DROP_ANGLE]          = []
    msg[Field.ERROR_CODE]          = 0
    msg[Field.DESCRIPT]            = ""

    return msg

def create_json_inspection_msg(data:InspectionData, errorData:ErrorData) -> str:
    msg = dict()
    msg[Field.TYPE]                = 0
    msg[Field.GOB_MASS_OUT]        = data.gob_mass_out
    msg[Field.GOB_VOLUME_OUT]      = data.gob_volume_out
    msg[Field.GOB_LENGTH_OUT]      = data.gob_length_out
    msg[Field.GOB_DIAMETER_OUT]    = data.gob_diameter_out
    msg[Field.GOB_DIAMETERS_LAYER] = data.gob_diameter_layer
    msg[Field.REF_ROI_PARAM]       = data.ref_roi_param
    msg[Field.REF_IMG]             = data.ref_img
    msg[Field.GOB_DENSITY]         = data.densities
    msg[Field.TEMPS_OUT]           = data.temps_out
    msg[Field.TEMP_TREND_OUT]      = data.temp_trend_out
    msg[Field.DROP_ANGLE]          = data.drop_angle
    msg[Field.ERROR_CODE]          = errorData.error_code
    msg[Field.DESCRIPT]            = errorData.desc

    return json.dumps(msg)
