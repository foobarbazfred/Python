#!/usr/bin/env  python

#
# driver for MaixSense A010 by CPython
#



DEFAULT_BAUD = 115200

BAUD_TABLE = {
    0: 9600, 1: 57600, 2: 115200, 3: 230400,
    4: 460800, 5: 921600, 6: 1000000, 7: 2000000,
    8: 3000000,
}

BINN_MODE_100X100 = 1
BINN_MODE_50X50 = 2
BINN_MODE_25X25 = 4

import time

class A010:

    def __init__(self,serial):

          self.serial = serial
          self.unit = None
          self.col = None
          self.row = None
          self.image_last_seq_number = -1  # var for read image
          self.received_lest = b''   # var for read image

    #
    # handling only bytes type
    # mode is str type
    # return value is int or None
    #
    def get_mode_setting(self, mode, verbose=False):
    
        #import pdb
        #pdb.set_trace()
    
        # if in waitng..
        while self.serial.in_waiting > 0:
            dummy = self.serial.read(self.serial.in_waiting)
            if verbose:
                print('dummy', dummy)
            time.sleep(1)
    
        #send
        send_bytes = f'AT+{mode}?\r'.encode('ascii')
        if verbose:
            print('send: ', send_bytes)
        self.serial.write(send_bytes)
        #time.sleep(0.5)
    
        # receive
        recv_bytes = self.serial.readline()           # read(max_len) 
        if verbose:
            print('received: ', recv_bytes)
    
        split_mark = f'{mode}='.encode('ascii')
        if (split_mark) in recv_bytes:
           value_bytes = recv_bytes.split(b'\r\n')[0].split(split_mark)[1]
           return int(value_bytes)
        else:
           return None
    
    #
    # handling only bytes type
    # mode is str type
    # value in arg is int
    # return True or False
    def set_mode(self, mode, value, verbose=False):
    
        verbose = True
    
        #send
        send_str = f'AT+{mode}={value:d}\r'
        if verbose:
            print('send: ', send_str)
        send_bytes = send_str.encode('ascii')
        self.serial.write(send_bytes)
        #time.sleep(0.5)
    
        # receive
        recv_bytes = self.serial.readline()   # read(serial.in_waiting) 
        if verbose:
            print('received: ', recv_bytes)
    
        if b'OK' in recv_bytes:
            return True
        else:
            return False
    
    #
    #  set ISP mode
    #  argument
    #      ISP_ON 
    #      ISP_OFF
    #  return value
    #
    ISP_ON = 1
    ISP_OFF = 0
    def set_ISP_mode(self, type):
    
        print('start to off')
        #get setting value
        recv = set_mode(self.serial, 'ISP', type)
        time.sleep(1)
    
        # wait for switch transfer
        while self.serial.in_waiting > 0:
            dummy = self.serial.read(self.serial.in_waiting)
            #print('dummy', dummy)
            time.sleep(0.5)
    
        return recv
    
    #
    #  get ISP mode
    #  return value
    #      b'0' : ISP off
    #      b'1' : ISP on
    #
    def get_ISP_mode(self, verbose=False):
    
        #get setting value
        recv = self.get_mode_setting('ISP', verbose)
        return recv
    
    def show_ISP_setting(self, verbose=False):
    
        resp = self.get_ISP_mode(verbose)
        if resp == ISP_ON:
           print('ISP: on (Image Signal Processor)')
        elif resp == ISP_OFF:
           print('ISP: off (Image Signal Processor)')
        else:
           print('Error! ISP is unknown setting')
    
    # type
    #
    # BINN_MODE_100X100
    # BINN_MODE_50X50
    # BINN_MODE_25X25
    #
    
    def set_BINN_mode(self, type):
        recv = self.set_mode('BINN', type)
        if recv:
            if type == BINN_MODE_100X100:
               self.col = 100
               self.row = 100
            elif type == BINN_MODE_50X50:
               self.col = 50
               self.row = 50
            elif type == BINN_MODE_25X25:
               self.col = 25
               self.row = 25

        time.sleep(1)
    
        # wait for switch transfer
        while self.serial.in_waiting > 0:
            dummy = self.serial.read(self.serial.in_waiting)
            #print('dummy', dummy)
            time.sleep(0.5)




    
        return recv
    
    def get_BINN_mode(self, verbose=False):
    
        #get setting value
        recv = self.get_mode_setting('BINN', verbose)
        return recv
    
    def show_BINN_setting(self, verbose=False):
    
        resp = get_BINN_mode(verbose)
        if resp == BINN_MODE_100X100:
           print('BINN: output 100x100 pixel')
        elif resp == BINN_MODE_50X50:
           print('BINN: output 50x50 pixel')
        elif resp == BINN_MODE_25X25:
           print('BINN: output 25x25 pixel')
        else:
           print('Error! BINN is unknown setting')
    
    #
    # disp_target
    # args:
    #   disp_target:
    #     'lcd'
    #     'usb'
    #     'uart'
    #
    def set_DISP_mode(self, disp_target,on_off):
    
        if disp_target not in ('lcd', 'usb', 'uart'):
              return('Error! not supported target')
    
    
        if disp_target == 'lcd':
               flag = 0x01
        elif disp_target == 'usb':
               flag = 0x02
        elif disp_target == 'uart':
               flag = 0x04
    
        current_setting = self.get_DISP_mode()
        if current_setting:
            current_setting = int(current_setting)
        else:
            print('Error! can not get DISP setting')
            return None
    
        if on_off:      # if on
           new_setting = current_setting | flag
        else:
           new_setting = current_setting & (~flag)
    
        return self.set_mode('DISP', new_setting)
    
    def get_DISP_mode(self, verbose=False):
    
        return self.get_mode_setting('DISP', verbose)
    
    def show_DISP_setting(self, verbose=False):
    
        resp = self.get_DISP_mode(verbose)
        if verbose:
            print(resp)
        disp_mode = int(resp)
        if disp_mode >=0 and disp_mode <= 7:
            print('DISP: ', end='')
            if disp_mode & 1:
               print('lcd on', end=' ')
            if disp_mode & 2:
               print('usb on', end=' ')
            if disp_mode & 4:
               print('uart on', end=' ')
            print('')
        else:
            print('Error! DISP is out of range')
    
    def get_BAUD_mode(self):
    
        #get setting value
        recv = self.get_mode_setting('BAUD')
        return recv
    
    def show_BAUD_setting(self):
    
        pdb.set_trace()
        resp = get_BAUD_mode(ser)
        baud_type = int(resp)
        if baud_type in BAUD_TABLE:
            baud_rate = BAUD_TABLE[baud_type]
            print('BAUD:',  baud_rate , '(uart baudrate bps)')
        else:
           print('Error! BAUD is unknown setting')
    
    def get_UNIT_mode(self):
    
        return self.get_mode_setting('UNIT')
    
    def set_UNIT(self, unit):
    
        if unit >=0 and unit <= 9:
              pass
        else:
           print('Error! in UNIT, value is out of range')
           return None

        ret = self.set_mode('UNIT', unit)
        if ret:
           self.unit = unit
        return ret
    
    def show_UNIT_setting(self):
    
        resp = self.get_UNIT_mode()
        unit = int(resp)
        if unit >= 0 and unit <= 9:
            print(f'UNIT: {unit:d}', end='')
            if unit == 0:
                print(' (default unit)')
            else:
                print(' (quantize unit)')
        else:
           print('Error! UNIT is unknown setting')
    
    def get_FPS_mode(self):
    
        return get_mode_setting('FPS')
    
    def set_FPS(self, fps):
    
        if fps >= 1 and fps <= 19:
                 pass
        else:
             print('Error! value is out of range')
             return None
        return self.set_mode('FPS', fps)
    
    def show_FPS_setting(self):
    
        resp = self.get_FPS_mode()
        fps = int(resp)
        if fps >= 1 and fps <= 19:
           print(f'FPS: {fps:d} (frames per second)')
        else:
           print('Error! FPS is out of range')
    
    
    def parse_received(self, received):
       header = received[0:2]
       length = received[2:4]
       attributes = received[4:4+16]
       images = received[4+16: 4+16+25*25]
       parity = received[4+16+25*25:4+16+25*25+1]
       end_mark = received[4+16+25*25+1:4+16+25*25+2]
       return header,  length, attributes, images, parity, end_mark
    
    def parse_attributes(self, attributes):
       row_size = attributes[10]
       col_size = attributes[11]
       seq_number = int.from_bytes(attributes[12:14], 'little')
       return row_size, col_size, seq_number
    
    def is_sync(self, received):
       if len(received) >= 2 and received[0] == 0x00 and received[1] == 0xff:
          return True
       else:
          return False
    
    def read_image(self):
    
        received = b''
        
        while True:
            # wait until sync
            while not self.is_sync(received):
               if self.serial.in_waiting > 0:
                   received = self.serial.read(self.serial.in_waiting)
               else:
                   time.sleep(0.01)
        
            while len(received) < 647:
                if self.serial.in_waiting > 0:
                    received += self.serial.read(self.serial.in_waiting)
                    print('r', len(received), end='')
                else:
                   time.sleep(0.01)
        
            #print('read complete', len(received))
            _,  length, attributes, images, parity, _ = self.parse_received(received)
            #print(attributes)    
            col_size, row_seize, seq_number = self.parse_attributes(attributes)
            if seq_number > self.image_last_seq_number:
                print('received new received', seq_number)
                self.image_last_seq_number = seq_number
                if len(received) > 647:
                      self.received_lest = received[647:]
                else:
                      self.received_lest = b''
                break
            else:
                #print('received same received', seq_number)
                if len(received) == 647:
                      received = b''
                else:
                      received = received[647:]
                time.sleep(0.05)
        
        return images
    
    def get_depth(self, image):
         depth_array = [[val * self.unit / 10 for val in image[x : x + self.col]] for x in range(0, self.col * self.row, self.col)]
         return depth_array
    
    

#-----------------------------------------

def main():
    import serial
    ser = serial.Serial(PORT, DEFAULT_BAUD, timeout=1)
    a010 = A010(ser)
    a010.set_DISP_mode('usb', False)
    a010.set_UNIT(9)
    a010.set_FPS(4)
    a010.set_BINN_mode(BINN_MODE_25X25)
    a010.set_DISP_mode('usb', True)
    while True:
        image = a010.read_image()
        print('-----------------------------------')
        print(image)
        print(a010.get_depth(image))

if __name__ == '__main__':
    main()

# 
# 
# 
# 
# 
# 
# 
#     if False:
#       print('serial test')
#       with serial.Serial(PORT, DEFAULT_BAUD, timeout=1) as ser:
#     
#         # send
#         ser.write(b"+AT\r")
#     
#         # receive
#         resp = ser.read(64) 
#         print(resp)
#     
#         set_mode_setting()
#     
#         show_ISP_setting(ser)
#         show_BINN_setting(ser)
#         show_DISP_setting(ser)
#         show_BAUD_setting(ser)
#         show_UNIT_setting(ser)
#         show_FPS_setting(ser)
#     
#     
#     print('bye')
#     
#     
#     if False:
#       show_ISP_setting(ser)
#       show_BINN_setting(ser)
#       show_DISP_setting(ser)
#       show_BAUD_setting(ser)
#       show_UNIT_setting(ser)
#       show_FPS_setting(ser)
#     
#     if False:
#       # test for ISP
#       set_ISP_mode(ser,ISP_OFF)
#       show_ISP_setting(ser,verbose=True)
#       set_ISP_mode(ser,ISP_ON)
#       show_ISP_setting(ser, verbose=True)
#     
#     
#     # test for BINN
#     #  set_BINN_mode(ser,BINN_MODE_100X100)
#     #  show_BINN_setting(ser,verbose=True) 
#      
#     #  set_BINN_mode(ser,BINN_MODE_50X50)
#     #  show_BINN_setting(ser,verbose=True)
#     
#     
#     if False:
#       
#      set_BINN_mode(ser,BINN_MODE_25X25)
#      show_BINN_setting(ser,verbose=True)
#     
#     #  set_UNIT(ser, 0)
#     #  show_UNIT_setting(ser)
#     
#        
#      set_UNIT(ser, 9)
#      show_UNIT_setting(ser)
#     
#     #  set_FPS(ser, 1)
#     #  show_FPS_setting(ser)
#     
#     #  set_FPS(ser, 19)
#     #  show_FPS_setting(ser)
#       
#      set_FPS(ser, 3)
#      show_FPS_setting(ser)
#     
#     if False:
#     
#       show_DISP_setting(ser, True)
#       set_DISP_mode(ser,'usb', True)
#       show_DISP_setting(ser,True)
#     
#     # serial test
#     # b'OK\r\n'
#     # bye
#       
# 
