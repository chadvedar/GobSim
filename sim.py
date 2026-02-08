import numpy as np
import matplotlib.pyplot as plt
import time

from InspectionService.Service import Service
from InspectionService.ServiceProtocol import InspectionData

from matplotlib.axes import Axes
from matplotlib.animation import FuncAnimation
from typing import List

class Field:
    def __init__(self, size:float=100.0):
        self.size   : float = size
        self.p_time : float = None
        self.init_field()
    
    def set_field_size(self):
        self.ax.set_ylim([0.0, self.size])

    def update(self, frame):
        self.c_time = time.time()
        if not type(self.p_time) is type(None): 
            dt = self.c_time - self.p_time

            self.ax.clear()
            # self.ax.set_aspect('equal')
            self.set_field_size()
            self.frame_callback(dt)

        self.p_time = self.c_time
    
    def init_field(self):
        self.fig, self.ax = plt.subplots(nrows=1, ncols=1)
        self.set_field_size()

    def start(self):
        self.fig.canvas.mpl_connect('close_event', self.on_close)
        self.fig.canvas.mpl_connect('key_press_event', self.on_press)
        self.ani = FuncAnimation(self.fig, self.update, interval=0.0001, cache_frame_data=False)

    def get_axis(self) -> Axes:
        return self.ax
    
    def spin(self):
        plt.show()

    def on_close(self, event):
        self.ani.event_source.stop()
        plt.close('all')
    
    def on_press(self, event):
        pass

    def frame_callback(dt):
        pass

class PlotData:
    def __init__(self, limit_num=100):
        self.data_x : list = []
        self.data_y : list = []
        self.limit_num = limit_num
    
    def add(self, x, y):
        if len(self.data_x) >= self.limit_num:
            self.data_x.pop(0)
        if len(self.data_y) >= self.limit_num:
            self.data_y.pop(0)
        
        self.data_x.append(x)
        self.data_y.append(y)

class GobProductionDynamic:
    def __init__(self, 
                 server              : Service,
                 init_tube_height    : float = 2.0,
                 init_plunger_height : float = 2.0,
                 sheer_cut_freq      : float = 1.0,
                 liquid_speed_in     : float = 1.0,
                 damping_coeff       : float = 0.1,
                 plunger_coeff       : float = 0.3,
                 number_plunger      : int   = 2,
                 gob_density         : float = 100.0
        ):

        self.damp_coeff     = damping_coeff
        self.plung_coeff    = plunger_coeff
        self.gob_density    = gob_density
        self.number_plunger = number_plunger
        self.server         = server

        self.vin      = liquid_speed_in
        self.h_tube   = init_tube_height
        self.h_plung  = init_plunger_height * np.ones((self.number_plunger, 1))
        self.t_c      = sheer_cut_freq

        self.gob_m = np.zeros((self.number_plunger, 1))
        self.gob_v = np.zeros((self.number_plunger, 1))

        self.gob_cnt : int = 0
        self.list_gob_mass : List[PlotData] = [PlotData() for _ in range(self.number_plunger)]
    
    def run_product(self, ax:Axes):
        gob_data = InspectionData()
        gob_data.gob_mass_out = [[0.0] for _ in range(self.number_plunger)]
        self.gob_cnt += 1

        for i in range(self.number_plunger):
            self.gob_v[i][0] = self.gob_out_volume(i)
            self.gob_m[i][0] = self.gob_v[i][0] * self.gob_density

            gob_data.gob_mass_out[i][0] = self.gob_m[i][0]
            gob_data.gob_volume_out = [25136.0603906294, 23936.50147909632]
            gob_data.gob_length_out = [97.19756635768142, 95.47846425909484]
            gob_data.gob_diameter_out = [17.612106735371583, 17.326363240556216]
            gob_data.gob_diameter_layer = [[12.97093366090916, 16.933479498148557, 17.12693371379777, 19.333405454303858, 21.72086877172269], [12.8922041888399, 16.731606671529722, 16.678007590410658, 18.651003526101775, 21.71053462184841]]
            gob_data.temps_out = [[1151.9827676034486, 1152.2396140387166], [1150.5827023176646, 1150.497110983175]]
            gob_data.drop_angle = [[-180.6073104675117, -2.850126407838422e-25], [2.777432213565234, -1.8917371579978808e-26]]
            
            self.add_gob_to_data_plot(gob_mass=self.gob_m[i][0], i=i)
            self.plot_gob_data_plot(i=i, ax=ax)
        
        self.server.set_inspection_data(inspection_data=gob_data)
    
    def adjust_tube_height(self, height_step:float):
        self.h_tube += height_step

    def adjust_plunger_height(self, plunger_index:int, height_step:float):
        self.h_plung[plunger_index][0] += height_step

    def add_gob_to_data_plot(self, gob_mass:float, i:int):
        self.list_gob_mass[i].add(x=self.gob_cnt, y=gob_mass)
    
    def plot_gob_data_plot(self, i:int, ax:Axes):
        ax.plot(self.list_gob_mass[i].data_x, self.list_gob_mass[i].data_y, '-')

    def gob_out_volume(self, i:int):
        return (self.h_tube * self.vin * (1- self.damp_coeff) + self.plung_coeff * self.h_plung[i][0])*self.t_c

    def change_density(self, ref_weight:float):
        self.gob_density = ref_weight / self.gob_v[0][0]

def on_press(event, prod:GobProductionDynamic):
    h_step = 0.1

    if event.key == '+':
        prod.h_tube += h_step
    elif event.key == '-':
        prod.h_tube -= h_step
    elif event.key == '7':
        prod.h_plung[0][0] += h_step
    if event.key == '8':
        prod.h_plung[0][0] -= h_step
    elif event.key == '4':
        prod.h_plung[1][0] += h_step
    elif event.key == '5':
        prod.h_plung[1][0] -= h_step

if __name__ == "__main__":
    field = Field(size = 1000.0)
    field_axis = field.get_axis()

    server = Service()
    gobProduction = GobProductionDynamic(server=server)

    server.tube_adjust_callback = gobProduction.adjust_tube_height
    server.plunger_adjust_callback = gobProduction.adjust_plunger_height
    server.set_gob_density_callback = lambda ref_weight_list: gobProduction.change_density(ref_weight=ref_weight_list[0])

    server.init()
    server.start()

    field.frame_callback = lambda dt: gobProduction.run_product(ax=field_axis)
    field.on_press = lambda event : on_press(event, gobProduction)

    field.start()
    field.spin()