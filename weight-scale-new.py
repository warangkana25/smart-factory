import socket
import time
import requests
import mysql.connector
from datetime import datetime

HOST = "192.168.9.15"
PORT = 9999
URL = 'http://192.168.9.9:8001/api/device/measurement'

def CreateFile(fname):
    try:
        file = open("logs_weight_scale/" + fname, 'a')
        file.close()
        return '1'
    except:
        return '0'

def Logfile(ddate, data_input, status, t_text):
    try:
        dtime = time.strftime("%H:%M:%S")
        file = open("logs_weight_scale/" + ddate + ".log", 'a+')
        file.write(dtime + ' ' + str(data_input) + ', ' + str(status) + ', ' + str(t_text) + '\n')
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
            if a in range(10):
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
        print(f"MySQL Error: {err}")

def SendToServer_WSC(wsc):
    # ถ้า wsc เป็น 0 หรือค่าว่าง ไม่ต้องส่ง คืน dict ว่างแทน None
    if wsc in ['0', '00', '00.000']:
        print(f"wsc value is zero ({wsc}), skipping send.")
        return {}

    null = ""
    PARAM_wsc = {'code': 'WSC01', 'value': wsc}
    try:
        response = requests.get(url=URL, params=PARAM_wsc, timeout=10)
        SendToMySQL249(wsc)
        Logfile(time.strftime("%d-%m-%Y"), PARAM_wsc, null, null)
        try:
            return response.json()
        except:
            return {"status": response.status_code}
    except requests.exceptions.RequestException as e:
        print(f"Request error: {e}")
        return {}

while True:
    date = time.strftime("%d-%m-%Y")
    CreateFile(date + ".log")
    save_log = []
    data_keys = []
    send_status = ''

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = s.connect_ex((HOST, PORT))

        if result == 0:
            print("Port is open", result)
            null = ""
            print('connect')

            data = s.recv(1024).decode('ascii')  # รับข้อมูลจริงจาก socket
            reg_data = data
            print('data =>', data)

            if reg_data != '':
                wsc_value = listToString(splitData(reg_data))
                print('reg_data =>', reg_data)

                dict_wsc = SendToServer_WSC(wsc_value)

                # ✅ เช็ค None และ dict ว่างก่อนใช้ .items()
                if not dict_wsc:
                    send_status = "No data sent (weight is zero or send failed)"
                elif dict_wsc.get("status") == 200:
                    send_status = "Send All Success"
                else:
                    for key_wsc, value_wsc in dict_wsc.items():
                        if value_wsc != 200:
                            data_keys.append(key_wsc)
                    if data_keys:
                        send_status = str(data_keys) + " Send Error"
                    else:
                        send_status = "Send All Success"

                save_log.append("WSC " + wsc_value)
                status_text = str(send_status)
                Logfile(date, reg_data, status_text, str(', '.join(save_log)))

            time.sleep(1)

        else:
            print("Port is not open", result)
            s.close()
            time.sleep(5)  # รอก่อน retry

    except socket.error as e:
        null = ""
        status_text = "No Connected"
        error = f'failed: {e}'
        print('error', status_text, error)
        Logfile(date, status_text, error, null)
        time.sleep(5)  # รอก่อน retry

    finally:
        try:
            s.close()
        except:
            pass