import socket
import time
import requests
import mysql.connector
from datetime import datetime

HOST = "192.168.9.15"
PORT = 9999
URL = 'http://192.168.9.9:8001/api/device/measurement'

data = None
def CreateFile(fname):
    try:
        file = open("logs_weight_scale/" + fname,'a')
        file.close()
        return '1'
    except:
        return '0'

def Logfile(ddate, data_input, status, t_text):
    try:
        dtime = time.strftime("%H:%M:%S")
        file = open("logs_weight_scale/" + ddate + ".log",'a+')
        file.write(dtime + ' ' + data_input + ', ' + status + ', ' + t_text + '\n') 
        file.close()
        return '1'
    except:
        return '0'

def splitData(data):
    splitData = []
    splitData = data.strip('$')
    for x in splitData:
        try:
            a = int(x[0])
            if(a in range(10)):
                mylist = [i for i in splitData[0:-3]]
                mylist.append('0')
                return mylist
        except:
            stringData = '00.000'
            return stringData

def listToString(mylist):
    str = ""
    for i in mylist:
        str += i
    return str

def SendToMySQL249(weight):
    try:
        timestamp = time.strftime("%Y%m%d%H%M%S")
        con_mysql = mysql.connector.connect(
            host="192.168.8.248",
            port=3306,
            # user="Weigher",
            # password="weigher2026",
            user="weigher2026",
            password="Weigher2026",
            database="as400con"
        )
        cur_mysql = con_mysql.cursor()
        sql_mysql = "INSERT INTO weigher (weight, time) VALUES (%s, %s)"
        print('data 249 =>', weight, timestamp)
        cur_mysql.execute(sql_mysql, (weight, timestamp))
        con_mysql.commit()
        cur_mysql.close()
        con_mysql.close()
        print("Data inserted into MySQL successfully")
    except mysql.connector.Error as err:
        print(f"Error: {err}")

def SendToMySQL250(weight):
    try:
        time_now = datetime.now()
        time = time.strftime("%Y%m%d%H%M%S")
        con_mysql = mysql.connector.connect(
            host="192.168.8.250",
            port="3308",
            user="weigher",
            password="Weigher2024",
            database="as400con"
        )
        cur_mysql = con_mysql.cursor()
        sql_mysql = "INSERT INTO weigher (weight, time, timestamp, processed) VALUES (%s, %s, %s, %s)"
        print('data 250 =>', weight, time, time_now)
        cur_mysql.execute(sql_mysql, (weight, time, time_now, 0))
        con_mysql.commit()
        cur_mysql.close()
        con_mysql.close()
        print("Data inserted into MySQL successfully")
    except mysql.connector.Error as err:
        print(f"Error: {err}")

# def SendToServer_WSC(wsc):
#     SEND_wsc = {}
#     PARAM_wsc = {}
#     wsc = wsc
#     if wsc != '0' and wsc != '00' and wsc != '00.000' :
#         null = ""
#         PARAM_wsc = {'code': 'WSC01','value': wsc}
#         SEND_wsc = requests.get(url = URL, params = PARAM_wsc)
#         SendToMySQL249(wsc)
#         # SendToMySQL250(wsc)
#         dict_wsc = SEND_wsc.status_code
#         Logfile(date, PARAM_wsc, null, null)
#         return dict_wsc
def SendToServer_WSC(wsc):
    if wsc not in ['0', '00', '00.000']:
        null = ""
        PARAM_wsc = {'code': 'WSC01', 'value': wsc}
        response = requests.get(url=URL, params=PARAM_wsc)

        SendToMySQL249(wsc)
        Logfile(date, PARAM_wsc, null, null)

        try:
            return response.json()
        except:
            return {"status": response.status_code}

while 1:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # result = sock.connect_ex((HOST,PORT))
    # if result == 0:
    #     print ("Port is open", result)
    # else:
    #     print ("Port is not open", result)
    #     sock.close()
    date = time.strftime("%d-%m-%Y")
    CreateFile(date + ".log")
    save_log = []
    data_keys = []
    send_status = ''
                               
    try:  
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = s.connect_ex((HOST,PORT))
        # s.connect((HOST, PORT))
        if result == 0:
            print("Port is open", result)
            # s.settimeout(10)
            # s.sendall(b'Hello, world')
            null = ""
            print('connect')
            # data = s.recv(1024).decode('ascii')

            data = "$01.973\n\r"
            # data = "0"
            # data = "Start Uar"
            reg_data = data
            print('data =>', data)
            if (reg_data != ''):
                dict_wsc = SendToServer_WSC(listToString(splitData(reg_data)))
                # mysql_wsc = SendToMySQL(listToString(splitData(reg_data)))
                print('reg_data =>', reg_data)
                if (dict_wsc == 200):
                    send_status = "Send All Success"
                else:
                    for key_wsc, value_wsc in dict_wsc.items():
                        if value_wsc != 200:
                            data_keys.append(key_wsc)
                    send_status = str(data_keys) + " Send Error"
                save_log.append("WSC " + str(listToString(splitData(reg_data))))
                status_text = str(send_status)
                Logfile(date, reg_data, status_text, str(', '.join(save_log)))
                time.sleep(1)
            # Logfile(status, null, null, null)
            # s.close()
            # time.sleep(1)
        else:
            print ("Port is not open", result)
            s.close()
    except socket.error as e:
        null = ""
        status_text = "No Connected"
        error = (f'failed: {e}')
        print('error', status_text)
        Logfile(date, status_text, str(error), null)
        s.close()
        time.sleep(1)
        
