from pyModbusTCP.client import ModbusClient
import time
import requests
import numpy as np

URL = 'http://192.168.9.9:8001/api/device/measurement'
# URL = 'http://127.0.0.1/api/device/measurement'

def CreateFile(fname):
  try:
    file = open("logs/" + fname,'a')
    file.close()
    return '1'
  except:
    return '0'

def Logfile(ddate,status,t_text):
  try:
    dtime = time.strftime("%H:%M:%S")
    file = open("logs/" + ddate + ".log",'a+')
    file.write(dtime + ' ' + status + ', ' + t_text + '\n') 
    file.close()
    return '1'
  except:
    return '0'

def calculate_prd(prd):
  if(prd[0] == 0):
    Fe_Zn_Pit = 0
    Waste_Pit = round((((prd[1]-5)-6553)*20000)/26214, 4)
    Uz_CT_Pit = round((((prd[2]-6553)*3400)/26214) - 285, 4)

  if(prd[1] == 0):
    Fe_Zn_Pit = round(((prd[0]-6553)*10000)/26214, 4)
    Waste_Pit = 0
    Uz_CT_Pit = round((((prd[2]-6553)*3400)/26214) - 285, 4)

  if(prd[2] == 0):
    Fe_Zn_Pit = round(((prd[0]-6553)*10000)/26214, 4)
    Waste_Pit = round((((prd[1]-5)-6553)*20000)/26214, 4)
    Uz_CT_Pit = 0
  
  if(prd[0] and prd[1] and prd[2] != 0):
    Fe_Zn_Pit = round(((prd[0]-6553)*10000)/26214, 4)
    Waste_Pit = round((((prd[1]-5)-6553)*20000)/26214, 4)
    Uz_CT_Pit = round((((prd[2]-6553)*3400)/26214) - 285, 4)

  Pit = [Fe_Zn_Pit, Waste_Pit, Uz_CT_Pit]
  print('prd', Pit)
  return Pit

# def calculate_utl(utl):
#   if(utl[0] == 0):
#     COD_Meter = 0
#   else:
#     COD_Meter = round(((((utl[0]-4)*0.08)/100)-4)/0.08, 4)
#   cod = [COD_Meter]
#   return cod

def Fire_Alarm(fa):
  fa_array = []
  for y in fa:
    if (y == False):
      fa_array.append(0)
    elif (y == True):
      fa_array.append(1)
  print('fa', fa_array)
  return fa_array

def PRD_Status(prd2):
  prd2_input = [prd2[0], prd2[1], prd2[8], prd2[9]]
  prd_array = []
  for z in prd2_input:
    if (z == False):
      prd_array.append(0)
    elif (z == True):
      prd_array.append(1)
  print('prd2', prd_array)
  return prd_array

def SendToServer_PRD(prd):
  SEND_prd = {}
  PARAM_prd = {}
  PRD = ['PRD01', 'PRD03', 'PRD04', 'PRD05', 'PRD02', 'PRD07', 'PRD08']
  prd = [prd[0], prd[1], prd[2], prd[3], prd[4], prd[5], prd[6]]
  dict_prd = {PRD[0]:'', PRD[1]:'', PRD[2]:'', PRD[3]:'', PRD[4]:'', PRD[5]:'', PRD[6]:''}
  for x in range(0,7):
    PARAM_prd[x] = {'code': PRD[x],'value': prd[x]}
    print('send', PARAM_prd[x])
    SEND_prd[x] = requests.get(url = URL, params = PARAM_prd[x])
    dict_prd[PRD[x]] = SEND_prd[x].status_code
  return dict_prd

def SendToServer_FA(fa):
  SEND_fa = {}
  PARAM_fa = {}
  FA = ['SAFETY01', 'SAFETY02', 'SAFETY03', 'SAFETY04', 'SAFETY05', 'SAFETY06', 'SAFETY07', 'SAFETY08', 'SAFETY09', 'SAFETY10', 'SAFETY11']
  fa = [fa[0], fa[1], fa[2], fa[3], fa[4], fa[5], fa[6], fa[7], fa[8], fa[9], fa[10]]
  dict_fa = {FA[0]:'', FA[1]:'', FA[2]:'', FA[3]:'', FA[4]:'', FA[5]:'', FA[6]:'', FA[7]:'', FA[8]:'', FA[9]:'', FA[10]:''}
  for y in range(0,11):
    PARAM_fa[y] = {'code': FA[y],'value': fa[y]}
    SEND_fa[y] = requests.get(url = URL, params = PARAM_fa[y])
    dict_fa[FA[y]] = SEND_fa[y].status_code
  return dict_fa

def SendToServer_UTL(utl):
  SEND_utl = {}
  PARAM_utl = {}
  UTL = ['UTL01']
  utl = [utl]
  dict_utl = {UTL[0]:''}
  for z in range(0,1):
      PARAM_utl[z] = {'code': UTL[z],'value': utl[z]}
      SEND_utl[z] = requests.get(url = URL, params = PARAM_utl[z])
      dict_utl[UTL[z]] = SEND_utl[z].status_code
  return dict_utl


def check_false(cnn_false):
  cnn_list = {'PRD': PRD_IP.open(), 'FA': FA_IP.open(), 'UTL': UTL_IP.open()}
  for i,j in list(cnn_list.items()):
    if(j == False):
      cnn_false.append(i)
  if cnn_false:
    connect_status = str(cnn_false) + ' is not connected, '
  else:
    connect_status = ''
  return connect_status

PRD_IP = ModbusClient(host="192.168.9.12", port=502, unit_id=1, auto_open=True)
PRD2_IP = ModbusClient(host="192.168.9.13", port=502, unit_id=1, auto_open=True)
FA_IP = ModbusClient(host="192.168.9.11", port=502, unit_id=1, auto_open=True)
UTL_IP = ModbusClient(host="192.168.9.14", port=502, unit_id=1, auto_open=True)

while 1:
  date = time.strftime("%d-%m-%Y")
  CreateFile(date + ".log")

  cnn_false = []
  data_keys = []
  save_log = []
  read_status = ''
  send_status = ''
  if(PRD_IP.open() and PRD2_IP.open() == True):
    prd_regs = PRD_IP.read_input_registers(0,3)
    prd2_regs = PRD2_IP.read_discrete_inputs(0,10)
    # print('prd', prd_regs)
    # print('prd2', prd2_regs)
    if prd_regs and prd2_regs:
      prd_regs_data = prd_regs
      prd2_regs_data = prd2_regs
      dict_prd = SendToServer_PRD(calculate_prd(prd_regs_data) + PRD_Status(prd2_regs_data))
      result_prd = all(element == 200 for element in dict_prd.values())
      if (result_prd):
        send_status = "Send All Success"
      else:
        for key_prd, value_prd in dict_prd.items():
          if value_prd != 200:
            data_keys.append(key_prd)
        send_status = str(data_keys) + " Send Error"
      save_log.append("PRD_Cal" + str(calculate_prd(prd_regs_data)) + ", PRD" + str(prd_regs_data + PRD_Status(prd2_regs_data)))

  if(FA_IP.open() == True):
    fa_regs = FA_IP.read_discrete_inputs(0,11)
    # print('fa_regs', fa_regs)
    if fa_regs:
      fa_regs_data = fa_regs
      dict_fa = SendToServer_FA(Fire_Alarm(fa_regs_data))
      # print(dict_fa)
      result_fa = all(element == 200 for element in dict_fa.values())
      if (result_fa):
        send_status = "Send All Success"
      else:
        for key_fa, value_fa in dict_fa.items():
          if value_fa != 200:
            data_keys.append(key_fa)
        send_status = str(data_keys) + " Send Error"
      save_log.append("FA" + str(Fire_Alarm(fa_regs_data)))

  if(UTL_IP.open() == True):
    utl_regs = UTL_IP.read_input_registers(520,2)
    # print('utl', utl_regs)
    if utl_regs:
      # utl_regs_decoder = np.array(utl_regs, np.int16)
      utl_regs_decoder = np.array(utl_regs).astype(np.int16)
      utl_regs_decoder.dtype = np.float32
      dict_utl = SendToServer_UTL(utl_regs_decoder)
      result_utl = all(element == 200 for element in dict_utl.values())
      if (result_utl):
        send_status = "Send All Success"
      else:
        for key_utl, value_utl in dict_utl.items():
          if value_utl != 200:
            data_keys.append(key_utl)
        send_status = str(data_keys) + " Send Error"
      save_log.append("UTL" + str(utl_regs_decoder))

  status_text = str(check_false(cnn_false))  + str(read_status) + str(send_status)

  Logfile(date, status_text, str(', '.join(save_log)))
  time.sleep(1)
