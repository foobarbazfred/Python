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



MAX_DEPTH=229.5 # 0xff * 9
MAX_SPEED = 40   # 20cm/frame

prev_depth = [[MAX_DEPTH] * 25 for _ in range(25)]

def update():
    max_diff = 0
    global prev_depth
    image = sensor.read_image()
    depth = sensor.get_depth(image)
    diff = [[0] * 25 for _ in range(25)]
    for y in range(25):
       for x in range(25):
           diff_frame = prev_depth[y][x] - depth[y][x]
           if diff_frame > 40 or diff_frame < -40:
               diff[y][x] = None
           else:
               if abs(diff_frame) > abs(max_diff):
                    max_diff = diff_frame
               diff[y][x] = diff_frame
    canvas_dist.delete("all")
    canvas_speed.delete("all")
    print(max_diff)
    #for y in range(25):
    #   for x in range(25):
    #       print(f'{diff[y][x]:.1f}', end=' ')
    #   print()

    for y in range(25):
        for x in range(25):
            cx = x * draw_width / 25 + offset
            cy = y * draw_height / 25 + offset
            r = int(max_r * (MAX_DEPTH - depth[y][x])/MAX_DEPTH)
            canvas_dist.create_oval(cx - r, cy - r, cx + r, cy + r, fill="lightblue")

            if diff[y][x] == None: 
                color = 'yellow'
                r = 2
            else:
                r = int(max_r * diff[y][x]/MAX_SPEED)
                if r > 0: 
                    color = 'red'
                else:
                    r *= -1
                    color = 'blue'
            canvas_speed.create_oval(cx - r, cy - r, cx + r, cy + r, fill=color)
    root.after(100, update)      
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
    sensor.set_FPS(5)    # 5 frame per sec
    sensor.set_BINN_mode(a010.BINN_MODE_25X25)
    sensor.set_DISP_mode('usb', True)
    return sensor

sensor = setup_a010(PORT)
update()
root.mainloop()









