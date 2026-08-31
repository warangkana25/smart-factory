import socket
import time
import requests
import mysql.connector

HOST = "192.168.9.15"
PORT = 9999
URL = 'http://192.168.9.9:8001/api/device/measurement'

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

def SendToServer_WSC(wsc):
    if wsc in ['0', '00', '00.000']:
        print(f"wsc value is zero ({wsc}), skipping send.")
        return {}

    null = ""
    PARAM_wsc = {'code': 'WSC01', 'value': wsc}
    try:
        response = requests.get(url=URL, params=PARAM_wsc, timeout=10)
        # SendToMySQL249(wsc)
        Logfile(date, PARAM_wsc, null, null)
        try:
            return response.json()
        except:
            return {"status": response.status_code}
    except requests.exceptions.RequestException as e:
        print(f"Request error: {e}")
        return {}

last_status = None  # None = unknown, True = connected, False = disconnected

while 1:
    date = time.strftime("%d-%m-%Y")
    CreateFile(date + ".log")
    save_log = []
    data_keys = []
    send_status = ''
                               
    try:  
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(10)
        result = s.connect_ex((HOST,PORT))
        # s.connect((HOST, PORT))
        if result == 0:
            print("Port is open", result)
            # s.sendall(b'Hello, world')
            null = ""
            print('connect')
            # if last_status != True:
            #     Logfile(date, "Connected", "", "")
            #     last_status = True
            data = s.recv(1024).decode('ascii')

            # data = "$01.973\n\r"
            # data = "0"
            # data = "Start Uar"
            reg_data = data
            print('data =>', data)
            if (reg_data != ''):
                wsc_value = listToString(splitData(reg_data))
                dict_wsc = SendToServer_WSC(wsc_value)
                print('reg_data =>', reg_data)
                if not dict_wsc:
                    send_status = "No data sent (weight is zero or send failed)"
                elif dict_wsc.get("status") == 200:
                    send_status = "Send All Success"
                else:
                    for key_wsc, value_wsc in dict_wsc.items():
                        if value_wsc != 200:
                            data_keys.append(key_wsc)
                    send_status = str(data_keys) + " Send Error" if data_keys else "Send All Success"
                save_log.append("WSC " + wsc_value)
                status_text = str(send_status)
                Logfile(date, reg_data, status_text, str(', '.join(save_log)))
            s.close()
            time.sleep(1)

        else:
            print("Port is not open", result)
            if last_status != False:
                error = f'connect_ex errno: {result}'
                Logfile(date, "Disconnected", error, "")
                last_status = False
            s.close()
            time.sleep(5)
    except socket.error as e:
        print('error', "No Connected", e)
        # if last_status != False:
        #     Logfile(date, "No Connected", f'failed: {e}', "")
        #     last_status = False
        s.close()
        time.sleep(5)

