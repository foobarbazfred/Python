#!/usr/bin/env  python

#
# A010 ToF Sensor demo  by CPython and tkinter
# use library :  a010.py by CPython
#

import tkinter as tk


screen_width = 1000
screen_height = 1000

offset = 50
draw_width=screen_width-offset*2
draw_height=screen_height-offset*2

max_r = draw_width/25/2

root = tk.Tk()
canvas_dist = tk.Canvas(root, width=screen_width, height=screen_height, bg="black")
canvas_dist.grid(row=0, column=0, padx=5, pady=5)

canvas_speed = tk.Canvas(root, width=screen_width, height=screen_height, bg="black")
canvas_speed.grid(row=0, column=1, padx=5, pady=5)

DEBUG=False


MAX_DEPTH = 229.5 # 0xff * 9
MAX_SPEED = 100   # 100cm/s


def update():
    max_diff = 0
    global prev_depth
    depth = sensor.get_depth(update_image = True)
    speed = sensor.get_speed(update_image = False)

    if speed is None:
         speed =  [[0] * 25 for _ in range(25)]
    canvas_dist.delete("all")
    canvas_speed.delete("all")
    #print(max_diff)
    #for y in range(25):
    #   for x in range(25):
    #       print(f'{diff[y][x]:.1f}', end=' ')
    #   print()

    for y in range(25):
        for x in range(25):
            cx = x * draw_width / 25 + offset
            cy = y * draw_height / 25 + offset

            # calc and draw depth graph
            r = int(max_r * (MAX_DEPTH - depth[y][x])/MAX_DEPTH)
            canvas_dist.create_oval(cx - r, cy - r, cx + r, cy + r, fill="lightblue")

            # calc and draw speed graph
            speed_in_pix =  speed[y][x]
            if abs(speed_in_pix) > MAX_SPEED:   # ignore if speed is over 100cm /s
                color = 'yellow'
                r = 2
            else: 
                r = int(speed_in_pix / MAX_SPEED * max_r)
                if r < 0: 
                    color = 'red'
                else:
                    r *= -1
                    color = 'blue'
            canvas_speed.create_oval(cx - r, cy - r, cx + r, cy + r, fill=color)
            if x == int(25/2) and y == int(25/2):
                   center_r = r

    if DEBUG:
        print(depth[int(25/2)][int(25/2)],speed[int(25/2)][int(25/2)], center_r, end='')
        if abs(speed[int(25/2)][int(25/2)]) > MAX_SPEED:
              print('<<<<<<<<<<<<<<<<<<<<<<<<<<<<<')
        else:
              print()
    root.after(100, update)       # every 10frames/sec
    prev_depth = depth

    
#
# setup and mainloop
#
import serial
import a010

PORT = "/dev/ttyUSB0"

def setup_a010(port):

    ser = serial.Serial(port, a010.DEFAULT_BAUD, timeout=1)
    sensor = a010.A010(ser)
    sensor.set_DISP_mode('usb', False)
    sensor.set_UNIT(9)
    sensor.set_FPS(4)    # 4 frames per sec
    sensor.set_BINN_mode(a010.BINN_MODE_25X25)
    sensor.set_DISP_mode('usb', True)
    return sensor

sensor = setup_a010(PORT)
update()
root.mainloop()









