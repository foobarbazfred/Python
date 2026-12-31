#!/usr/bin/env  python

#
# A010 ToF Sensor demo  by CPython and tkinter
# use library :  a010.py by CPython
#

import pdb
import json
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



def  flg0_on_toggle():
     draw_frame(frame_number)
def  flg1_on_toggle():
     pass
def  flg2_on_toggle():
     draw_frame(frame_number)

btn_frame = tk.Frame(root)
btn_frame.grid(row=1, column=0, columnspan=2, pady=5)

chk_frame = tk.Frame(root)
chk_frame.grid(row=2, column=0, columnspan=2, pady=5)

flg0_var = tk.BooleanVar(value=False) 
chk0 = tk.Checkbutton(chk_frame, text="moving av: time_w2", variable=flg0_var, command=flg0_on_toggle)
chk0.grid(row=2, column=0, padx=5, pady=5)
flg1_var = tk.BooleanVar(value=False) 
chk1 = tk.Checkbutton(chk_frame, text="moving av: time_w4", variable=flg1_var, command=flg1_on_toggle)
chk1.grid(row=2, column=1, padx=5, pady=5)

flg2_var = tk.BooleanVar(value=False) 
chk2 = tk.Checkbutton(chk_frame, text="moving av: space_ul", variable=flg2_var, command=flg2_on_toggle)
chk2.grid(row=2, column=2, padx=5, pady=5)


frame_number = 0
def next_scene():
    global frame_number

    if frame_number < max_frame_no - 1:
        frame_number += 1
        draw_frame(frame_number)

def prev_scene():
    global frame_number

    if frame_number > 0:
        frame_number -= 1
        draw_frame(frame_number)

def quit():
    root.quit()      # exit mainloop()
    root.destroy()   # destroy all of windows


tk.Button(btn_frame, text="<< back", width=10, command=prev_scene).pack(side="left", padx=10)
tk.Button(btn_frame, text="forward >>", width=10, command=next_scene).pack(side="left", padx=10)
tk.Button(btn_frame, text="quit", width=10, command=quit).pack(side="left", padx=10)


DEBUG=False

MAX_DEPTH = 229.5 # 0xff * 9
MAX_SPEED = 100   # 100cm/s


LOG_FILE='logs/a010_sensing.json'
data_frames = []
max_frame_no = None
def load_frames():
   
    global data_frames
    global max_frame_no

    fp = open(LOG_FILE, 'r')
    for line in fp:
        frame = json.loads(line)
        data_frames.append(frame)
    max_frame_no = len(data_frames)

def draw_frame(frame_number):
    max_diff = 0

    canvas_dist.delete("all")
    canvas_speed.delete("all")

    depth = data_frames[frame_number]['depth']
    speed = data_frames[frame_number]['speed']
    if flg0_var.get() and frame_number >= 2:   #  frame_number 0 : value of speed is none so, available >= 2 
        print('use moving average time_w:2')
        prev_speed = data_frames[frame_number-1]['speed']
    elif flg2_var.get():
        print('convlution on')
    else:
        print('moving average off')
        print('convlution off')

    for y in range(25):
        for x in range(25):
            cx = x * draw_width / 25 + offset
            cy = y * draw_height / 25 + offset

            # draw depth graph
            r = int(max_r * (MAX_DEPTH - depth[y][x])/MAX_DEPTH)
            canvas_dist.create_oval(cx - r, cy - r, cx + r, cy + r, fill="lightblue")

            # draw speed graph
            if speed:
                if flg0_var.get() and frame_number >= 2: 
                    speed_in_pix =  (speed[y][x] + prev_speed[y][x]) / 2
                elif flg2_var.get():
                    if y == 0:
                       speed_in_pix =  (speed[y][x] +  speed[y+1][x])/2
                    elif y == 24:
                       speed_in_pix =  (speed[y][x] + speed[y-1][x])/2
                    else:
                       speed_in_pix =  (speed[y][x] + speed[y-1][x] + speed[y+1][x])/3
                else:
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

        if abs(speed[int(25/2)][int(25/2)]) > MAX_SPEED:
              print('<<<<<<<<<<<<<<<<<<<<<<<<<<<<<')
        else:
              print()

    print('frame_number:', frame_number)
    #import sys, select, termios, tty

    #def inkey():
    # 入力があれば1文字を返し、なければ空文字列を返す(待たない)
    #key_in = None
    #print('>? ', end='')
    #wb#hile not key_in:
    #    if select.select([sys.stdin], [], [], 0)[0]:
    #        key_in = sys.stdin.read(1)
    #print(key_in)
    #root.after(500, update)       # 500msec  = every 2frames/sec


load_frames()    
draw_frame(0)
root.mainloop()









