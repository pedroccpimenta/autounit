
##################################################################################################
#                                                                                                #
# SENSITIVE CREDENTIALS – IMPORTANT                                                              #
# Before updating or pushing this code to GitHub, confirm that all credentials                   #
# and identifiable information are read from secure external files                               #
#                                                                                                #
# PCP, April 2026                                                                                #
# PCP, November 2026                                                                                #
#                                                                                                #
##################################################################################################  
   
## Standard modules
import datetime
import json
import re
import socket
#import sys
import time
#from decimal import Decimal
#from urllib.parse import quote

## Third-party packages
import pymysql
import pytz
import requests
import random
import snowflake.connector
import psycopg
import zoneinfo

from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient, NewTopic

#from sshtunnel import SSHTunnelForwarder

import os

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
#from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.serialization import load_pem_private_key


## Local imports
import clts_pcp as clts

# to sort
#import pandas as pd
import json
import datetime
#import pygsheets

import codecs
#import mysql.connector
#from mysql.connector import Error

import crate

## Local imports
import clts_pcp as clts


"""
Gets data snowflake platform.

PCP, April 2026 

"""

# clts profiling

tstart=clts.getts()


## Context gathering

# get hostanme and ip of the machine where the script is running
hostname=socket.gethostname()
hostname=socket.gethostname()[:30]

ip = requests.get('https://api.ipify.org').text

print("Server name:", hostname, "Public IP Address:", ip)

parts = __file__.replace('\\', "/").split('/')

script = parts[-1]    
if len(parts) > 1:
    channel = parts[-2]
    user = script.split("-")[0]
else:
    channel = 'd5hive:snowflake platform'
    user = "PCP"


if hostname[:4]=="srv-":
  enviro="render"
  script_path=os.path.abspath(__file__)
  script_name=os.path.basename(script_path)
  scriptname = script_name

else:
  enviro="flask"
  scriptname=__file__
  script_path=os.path.abspath(__file__)
  script_name=os.path.basename(script_path)
  scriptname = script_name

print(
      f"\n\n\nHOSTNAME - enviro"
      f"{hostname}"
      f"{enviro}"
      )


# Default configuration with alternatives documented  # to be deprecated
DEFAULT_PARAMS = {
    "verbose": True,            # alternatives: [True, False]
    "destination": "baze",      # alternatives: ['localhos',  'aiven']
    "send_mail": True,          # alternatives: [True, False]  
    "email_addresses": ["pedroccpimenta@gmail.com"]             # alternatives: ['ppimenta@umaia.pt', 'ppimenta@cm-maia.pt']
}


# Merge with DEFAULT_PARAMS
if True: 
  print (f"Default config: {DEFAULT_PARAMS}")

#clts.elapt[f"Default params:{DEFAULT_PARAMS}"] = clts.deltat(tstart)    #to be deperacted

config = DEFAULT_PARAMS
print(f"Updated config: {config}")

#clts.elapt[f"Updated params (1):{airflow_conf1}"] = clts.deltat(tstart)     
#clts.elapt[f"Updated params:{config}"] = clts.deltat(tstart)    

verbose = config['verbose']
destination = config['destination']
send_mail = config['send_mail']
email_addresses = config['email_addresses']

if verbose:
    print ("script file_name:", script)
    print ('config:', config)

now = str(datetime.datetime.now())[0:19]
today = now[:10]
hora=now[11:13]

context= f'Vd💦 | {hostname} ({ip}) | {channel} | {script} | {now} | * d5 comb *'

clts.setcontext(context)

# Execution options
datafrom = "database"
datafrom = "file"

if enviro=="render":    # temporary
  datafrom="database"

filepath1 = f"snflk_data_{now.replace(":", "_")}_run.json"
filepath2 = f"snflk_data_run.json"

sstatus="ok"

if enviro == "google.colab":
  snflkcreds = json.loads(userdata.get(f"{user}-snflkcreds.json"))
elif enviro == "render":
  print (" > loading", f"/etc/secrets/{user}-snflkcreds.json")
  snflkcreds = json.load(open(f"/etc/secrets/{user}-snflkcreds.json"))
else:
  print (" > loading", f"./secrets/{user}-snflkcreds.json")
  snflkcreds = json.load(open(f"./secrets/{user}-snflkcreds.json"))


threedaysago=datetime.datetime.now() - datetime.timedelta(days=3)
twodaysago=datetime.datetime.now() - datetime.timedelta(days=2)
yesterday=datetime.datetime.now() - datetime.timedelta(days=1)

if hora in   ['00','01', '02', '03', '04', '05',  '06', '07']:
  target=twodaysago      
elif hora in ['08', '09', '10', '11', '12', '13',  '14', '15']:
  target=yesterday
else:
  target=threedaysago

# To allow full testing when reading data from local file we need to set the target manually   

if enviro=='render':
  pass
else:
  pass
  #target= datetime.date(2026, 4, 27)
                         
if datafrom=="database":  

  try:
  #if True:
    clts.elapt[f"Preparing connection..."] = clts.deltat(tstart)    

    # read query from file
    if enviro=="render":
      ssqueryf="/etc/secrets/PCP-vs_sql_v3.json"
    else:
      ssqueryf="./secrets/PCP-vs_sql_v3.json"

    psqueryf=json.load(open(ssqueryf))
    psql=psqueryf['psql']
    #target = datetime.datetime.now() - datetime.timedelta(days=1) # necessary to extract data


    sql = psql.format(target=str(target)[:10])
  
    print ("sql_b_v3:", sql)          
    clts.elapt[f"sql:{sql}"] = clts.deltat(tstart)    
    #exit(0)

    if enviro=="render":
      with open(f"/etc/secrets/{snflkcreds['p8']}", 'rb') as key_file:
        private_key = load_pem_private_key(
              key_file.read(),
              password=snflkcreds['password'].encode('utf-8') 
        )
    
    else:
      #f2o = f"./secrets/{snflkcreds['p8']}"
      #print ("f2o:", f2o)
      with open(f"./secrets/{snflkcreds['p8']}", 'rb') as key_file:
        private_key = load_pem_private_key(
              key_file.read(),
              password=snflkcreds['password'].encode('utf-8') 
        )
    
    private_key_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
      )

    clts.elapt[f"Connecting..."] = clts.deltat(tstart)    

    conn = snowflake.connector.connect(
        user=snflkcreds['user'],                   # from credentials file
        account=snflkcreds['account'],             # from credentials file
        private_key=private_key_bytes,             # computed at run time 
        warehouse=snflkcreds['warehouse'],         # from credentials file 
        database=snflkcreds['database'],           # from credentials file
        schema=snflkcreds['schema'],               # from credentials file
        role=snflkcreds['role']                    # from credentials file
    )


    clts.elapt[f"Connected - getting data..."] = clts.deltat(tstart)    
    
  #else:
  #  exit(0)
  except Exception as e:
    print (f"Error: {e}")
    clts.elapt[f"error {e}"]=clts.deltat(tstart)
    sstatus="error"

  print("sstatus", sstatus)
  
  if sstatus=="ok":
    cursor = conn.cursor()

    cursor.execute(sql)
    result = cursor.fetchall()
    
    columns = [col[0] for col in cursor.description]

    # Convert rows to list of dictionaries
    result = [dict(zip(columns, row)) for row in result]
    clts.elapt[f"{len(result)} readings ({len(json.dumps(result))} bytes) extracted from snowflake"]= clts.deltat(tstart)


    # Writing received data as JSON to file
    if enviro=='render':
      with open(f"{filepath2}", 'w', encoding='utf-8') as f:
        f.write(json.dumps(result))
    else:
      with open(f"{filepath1}", 'w', encoding='utf-8') as f:
        f.write(json.dumps(result))
      with open(f"{filepath2}", 'w', encoding='utf-8') as f:
        f.write(json.dumps(result))
        
    conn.close()    

else:
  try:
    if verbose:
      print("Reading from:", os.path.abspath(f"/home/ppimenta/{filepath2}"))
    clts.elapt[f"Getting <b>data from file</b> {filepath2} (testing)"] = clts.deltat(tstart)    
    result=json.load(open(f"{filepath2}"))
  except Exception as e:
    clts.elapt[f"Error {e} getting data from file {filepath2} (testing) ❌"] = clts.deltat(tstart)    
    sstatus="error"

if sstatus=="ok" and result!=[]:

  if result!=[]:
    min_sampletime = min(d['SAMPLETIME'] for d in result)
    max_sampletime = max(d['SAMPLETIME'] for d in result)
    clts.elapt[f"{len(result)} data points between {min_sampletime} and {max_sampletime}."] = clts.deltat(tstart)
  else:
    clts.elapt[f" result is [] "] = clts.deltat(tstart)    

  # 
  # connecting to destination DBaaS   connecting to destination DBaaS   connecting to destination DBaaS   connecting to destination DBaaS  
  # connecting to destination DBaaS   connecting to destination DBaaS   connecting to destination DBaaS   connecting to destination DBaaS  
  #
  clts.elapt[f"Storing data in destination (comb) databases..."] = clts.deltat(tstart)    

  #destination_list = [ "aiven_acess"]
  destination_list = [ "neon_d5comb01", "crate_pedropimenta",  "aiven_acess_mysql"]

  for destination in destination_list:
    sstatus="ok"
    #clts.elapt[f"{destination}:"] = clts.deltat(tstart)    

    try:
    #if True:
      clts.elapt[f"Connecting to {destination}..."] = clts.deltat(tstart)   

      if enviro=="render":
          fcreds=f'/etc/secrets/{user}-{destination}.json'
      else:
          fcreds=f'./secrets/{user}-{destination}.json'
          
      creds = json.load(open(fcreds))

      if sstatus=="ok":

        if creds["dbms"]=="sql":
          timeout=20
          connection = pymysql.connect(
            host = creds['dest_host'],
            port = creds['port'],
            charset = "utf8mb4",
            cursorclass = pymysql.cursors.DictCursor,
            db = creds['database'],
            password = creds['password'],
            user = creds['username'],
            ssl={'verify_cert': True} ,
            connect_timeout = timeout,
            read_timeout = timeout,
            write_timeout = timeout,
          )

        elif creds["dbms"]=="sql_ssl":
          timeout=20
          connection = pymysql.connect(
            host = host,
            port = port,
            charset = "utf8mb4",
            connect_timeout = timeout,
            cursorclass = pymysql.cursors.DictCursor,
            db = creds['database'],
            password = creds['password'],
            user = creds['username'],
            read_timeout = timeout,
            write_timeout = timeout,
            ssl={"ca":f"./secrets/{creds['ssl_cert']}"}
          )
        elif creds["dbms"]=="crate":
          #print("... connecting to crate database...", creds)
          from crate import client
          connection = client.connect(
            creds["dest_host"],
            username=creds['username'],
            password=creds['password'],
            verify_ssl_cert=True,
            timeout=20

          )
          #cursor = connection.cursor()          
        elif creds["dbms"]=="postgrescs":
         
          # 3. Estabelece a conexão 
          connection = psycopg.connect(creds['connection_string'], connect_timeout=20)
          #tom= f"✅ Connection to (`{destination}`) type: {creds["dbms"]}"
          #clts.elapt[tom] = clts.deltat(tstart)  

        else:
          print (f"Unknown db (`{destination}`) type:", creds["dbms"])
          clts.elapt[f" - Unknown db (`{destination}`) type:", creds["dbms"]] = clts.deltat(tstart)  
          sstatus="error"

        if sstatus=="ok":
          cursor = connection.cursor()
          print (f"===================================== Connection to {destination} successfull ✅ ")
          clts.elapt[f" - connection to {destination} successfull ✅ "] = clts.deltat(tstart)    
      
      else:
        clts.elapt[f"{destination} not in catalog / recognized"] = clts.deltat(tstart)   
        print (f"Unknown db `{destination}`.")
        sstatus="error"
        pass

    except Exception as e:
      sstatus="error"
      tom = f" - connection to {destination} in error: `{e}` 🚧 "
      print(tom)
      clts.elapt[tom] = clts.deltat(tstart)    # add an entry to elapt dictionary

    #else:
    #  pass

    
    # Data access

    if sstatus=="ok":
      #if True:
      try:
        ## Data extraction, parsing and storing
        now = str(datetime.datetime.now())[:19]
        inserts = 0
        passes = 0

        insaq=0
        passaq=0

        #today = str(datetime.datetime.now())[:10]
        kr = 0
        maxk=5
        nk=0
        tabela=snflkcreds["tabela"]
        dbms = creds["dbms"]
        if dbms == "crate":
          tabela = snflkcreds["tabela"]
        elif dbms == "postgrescs":
          tabela = "doc.veolia_consumos"
        else:
          raise ValueError(f"database type {dbms} unknown.")

        #====
        CHUNK = 200
        tom = f" - aggregating the data in chunks of {CHUNK}."
        clts.elapt[tom] = clts.deltat(tstart)    # add an entry to elapt dictionary

        cols = "hostsource, deviceserial, reading, consumption, sampletime, meterserial, tstamp"

        ph = "?" if creds["dbms"] == "crate" else "%s"

        row_ph = (f"({ph}, {ph}, {ph}, {ph}, timezone('Europe/Lisbon', {ph}::timestamp), "
          f"{ph}, timezone('Europe/Lisbon', {ph}::timestamp))")
        
        #row_ph = ("(%s, %s, %s, %s, timezone('Europe/Lisbon', %s::timestamp), "
        #  "%s, timezone('Europe/Lisbon', %s::timestamp))")

        rows = []
        cursor=connection.cursor()
        for c in result:
          dt = datetime.datetime.strptime(c["SAMPLETIME"], "%d/%m/%Y %H:%M:%S")
          rows.append((hostname, c["DEVICESERIAL"], c["READING"], c["CONSUMPTION"],
                 dt, c["METERSERIAL"], now))
        
        new = 0
        lensql=0
        
        for i in range(0, len(rows), CHUNK):
            chunk = rows[i:i + CHUNK]
            sql = (
                f"INSERT INTO {tabela} ({cols}) VALUES "
                + ",".join([row_ph] * len(chunk))
                + " ON CONFLICT (meterserial, sampletime) DO NOTHING"
            ) 

            if kr ==1:  
              print ("sql:", sql)
              print ([x for r in chunk for x in r])
          
              #exit(0)
           
            cursor.execute(sql, [x for r in chunk for x in r])
            new += cursor.rowcount
            lensql = lensql + len(sql) + len (str([x for r in chunk for x in r])) 

            #inserts+=1
      
            kr=kr+1

        connection.commit()
        #clts.elapt[f"... {destination}:{inserts} inserts, {passes} passes (total:{inserts+passes}) ✅ "] = clts.deltat(tstart)    # add an entry to elapt dictionary
        
        tom=f"... {kr} chunks ({CHUNK}) to {destination} updated: {new} new points inserted (insert ignore) (len(sql): {lensql})"
        print(tom)
        clts.elapt[tom] = clts.deltat(tstart)

        cursor.close()
        connection.close()
        print("CLOSING WRITINGS !!!")
         
      except Exception as e:
        tom = f"... {destination} connection broke after {new} inserts"
        print(tom)
        clts.elapt[tom] = clts.deltat(tstart)    # add an entry to elapt dictionary

    else:
      tom = f" - 🚧 {script} failed in connecting to destination database `{destination}`."
      print (tom)
      clts.elapt[tom] = clts.deltat(tstart)    # add an entry to elapt dictionary

  

  #exit(1)
  # CHECKING IN *ONE* TABLE

  source_check = random.choice(["crate_pedropimenta", "neon_d5comb01"])

  print("Source check from {source_check}:")

  sstatus="ok"

  try:
  #if True:
    #clts.elapt[f"... connecting to {source_check} to stats"] = clts.deltat(tstart)   

    if enviro=="render":
        fcreds=f'/etc/secrets/{user}-{source_check}.json'
    else:
        fcreds=f'./secrets/{user}-{source_check}.json'
        
    creds = json.load(open(fcreds))

    if creds['dbms']=="crate":
      #print("... connecting to crate database...", creds)
      from crate import client
      connection = client.connect(
        creds["dest_host"],
        username=creds['username'],
        password=creds['password'],
        verify_ssl_cert=True
      )
      #cursor = connection.cursor()          

      zql = f"""
    SELECT EXTRACT(HOUR FROM sampletime) AS s_hour, count(*) AS nr
    FROM {snflkcreds['tabela']}
    WHERE sampletime >= '{str(target)[:10]} 00:00:00' AND sampletime <= '{str(target)[:10]} 23:59:59'
    GROUP BY s_hour
    ORDER BY s_hour
"""

    elif creds["dbms"]=="postgrescs":
     
      # 3. Estabelece a conexão 
      connection = psycopg.connect(creds['connection_string'])
      zql = f"""SELECT EXTRACT(HOUR FROM sampletime AT TIME ZONE 'Europe/Lisbon')::int AS s_hour,
       count(*) AS nr
FROM doc.veolia_consumos
WHERE sampletime >= TIMESTAMP '{str(target)[:10]} 00:00:00' AT TIME ZONE 'Europe/Lisbon'
  AND sampletime <=  TIMESTAMP '{str(target)[:10]} 23:59:59' AT TIME ZONE 'Europe/Lisbon'
GROUP BY s_hour
ORDER BY s_hour;"""

    tom = f"Charting - connection to `{source_check}` ✅"
    print(tom)
    clts.elapt[tom] = clts.deltat(tstart)  

    cursor=connection.cursor()  

    #zql = f"select HOUR(sampletime) as s_hour, count(*) as nr from {snflkcreds['tabela']} where sampletime like '{str(target)[:10]}%' group by s_hour order by s_hour;"
    #zql = f"select hour(sampletime) as s_hour, count(*) as nr from {snflkcreds['tabela']} where sampletime like '2026-05-01%' group by s_hour order by s_hour;"
    print("zql:", zql)      
    clts.elapt[zql] = clts.deltat(tstart)
    cursor.execute(zql)
    res=cursor.fetchall()
    cursor.close()
    connection.close()

    clts.elapt[f" - {source_check} closed."] = clts.deltat(tstart)


  except Exception as err:
    tom = f"charting from {source_check}: err: {err}"
    print(tom)
    clts.elapt[tom] = clts.deltat(tstart)

  clts.elapt[f"Sketching barchart:"] = clts.deltat(tstart)

  chart = "<table border=1 cellspacing=0 style='font-family:Montserrat'><tr><td colspan=24>Distribuição do número de leituras em BD pela hora do dia"
  linha1="<tr>"
  linha2="<tr>"
  linha3="<tr>"
  for r in res:
    thresh_max=460
    thresh_min=150

    if r[1] > thresh_max:
      hue = 120        # green
    elif r[1] < thresh_min:
      hue = 0          # red
    else:
      hue = int(r[1] / thresh_max * 120)  # gradient in between 490 and 150

    color = f"hsl({hue}, 100%, 45%)"

    linha1 = linha1 + f"<td align=center valign=bottom ><div title='{r[1]} leituras' style='width: 24px; height: {int(r[1]/5):0f}px; background: {color};'></div>"
    linha2 = linha2 + f"<td align=center><small>{r[1]}"
    linha3 = linha3 + f"<td align=center><small>{int(r[0]):02d}-{int(r[0])+1:02d}"

  chart = chart + linha1 + linha2+ linha3+ "</table>"

  clts.elapt[chart] = clts.deltat(tstart)

else:
  # Script arrived to (destination) database connection in error status 
  clts.elapt[f"Script arrived to storing step, but connection to source failed OR NO DATA WAS EXTRACTED."] = clts.deltat(tstart)    # add an entry to elapt dictionary
  pass


try:
  kafka_service = "kafka_mosure"
  user = "PCP"

  if enviro=="render":
    kcreds = json.loads(open(f'/etc/secrets/{user}-{kafka_service}.json', 'r').read())  
    pemloc =  f'/etc/secrets/{user}-{kafka_service}.pem'
    #pemfile = open(f'/etc/secrets/{user}-{kafka_service}.pem',"r").read()
  else:
    kcreds = json.loads(open(f'./secrets/{user}-{kafka_service}.json', 'r').read())  
    pemloc =  f'./secrets/{user}-{kafka_service}.pem'

  conf = {
      "bootstrap.servers": kcreds['bootstrap.servers'],
      "security.protocol": kcreds['security.protocol'],
      "sasl.mechanisms": kcreds["sasl.mechanisms"],
      "sasl.username": kcreds["sasl.username"],
      "sasl.password": kcreds["sasl.password"],
      "ssl.ca.location": pemloc
    }

  #print (json.dumps(conf, sort_keys=True, indent=2))


  p = Producer(conf)

  msg = { "tstamp": str(datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Lisbon")))[:19]  , "script":scriptname, "enviro":enviro}
  p.produce("data_collection", key="script", value=json.dumps(msg))
  p.flush()

  tom = "✅ message sent succesfuly to kafka@mosure"
  print(tom)
  clts.elapt[tom]=clts.deltat(tstart)

except Exception as err:
  tom = f"🚧 Error in kafka@mosure: {err}"
  print(tom)
  clts.elapt[tom]=clts.deltat(tstart)

# if send_mail and email_addresses and hora in [lista]:           
#    or randomly sends an email p < 0.01 ...
#    or as a function of inserts / passes ...
# ...

clts.elapt[f"Overall (before email): {str(datetime.datetime.now())[0:19]}"]=clts.deltat(tstart)

hora=str(datetime.datetime.now())[11:13]

if enviro=='render':
  #horaemail=['07', '11', '15',  "20" ]
  horaemail=[f"{h:02d}" for h in range(0, 24)]   ## temporary
else:
  horaemail=[f"{h:02d}" for h in range(0, 24)]   ## if running locally, always send emails

#if send_mail and email_addresses!=[] and hora in horaemail :   # This script is to be ran every 4 hours, so it only counts with 8 emails / day
if True:
  print ("Request to send at enviro:", enviro)

  toem=clts.listtimes()
  text = toem+"\nEsta é uma mensagem automática."

  subject = context

  
  html = "<html><body style=''font-family:Montserrat;''>"+toem+ "<hr color=orange>"
  html = html +f"This message (approx {len(html)+50}) is an automated notification from "+ context +"</body></html>"

  if enviro == "render" or hostname == "pc1395":
    import resend

    if enviro=="render":
      credsgmail=json.load( open("/etc/secrets/PCP-resend.json" ))
    elif hostname =="pc1395":
      credsgmail=json.load( open("secrets/PCP-resend.json" ))

    resend.api_key = credsgmail['api-key']

    for em in email_addresses:
      r = resend.Emails.send({
        "from": credsgmail['from'],
        "to": f"{em} <{em}>",
        "subject": subject,
        "html": html
      })
      print (f"email sending to {em}", r)
      time.sleep(3)
  else:

    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    import smtplib, ssl

    # V25
    print (" enviro:", enviro, "at hostname:", hostname)
    if enviro=="ender":
      epath="/etc/"
    else:
      epath="./"

    if enviro=="jupyter":
      credsgmail=json.loads(userdata.get('configGMail_PCP.json') )
    else:
      with open(f'{epath}secrets/configGMail_{hostname}.json', 'r') as fh:
        credsgmail=json.loads(fh.read())

    try:

        message = MIMEMultipart("alternative")
        message["Subject"] = subject


        message["From"]=credsgmail['UserFrom']
        message["To"]=", ".join(email_addresses)
        message["Reply-To"]="ppimenta@ipmaia.pt"


        # Turn these into plain/html MIMEText objects
        part1 = MIMEText(text, "plain")
        part2 = MIMEText(html, "html")

        # Add HTML/plain-text parts to MIMEMultipart message
        # The email client will try to render the last part first
        message.attach(part1)
        message.attach(part2)

        port=465 # SSL

        # Create a secure SSL context
        ssl_context = ssl.create_default_context()

        with smtplib.SMTP_SSL("smtp.gmail.com", port, context=ssl_context) as server:
          server.login(credsgmail['UserName'], credsgmail['UserPwd'])
          sender_email = credsgmail['UserFrom']
          server.sendmail(sender_email,email_addresses, message.as_string())
    except Exception as e:
        print('A notificação não foi enviada:', e)
        clts.elapt[f"email not sent ({e})"] = clts.deltat(tstart)       # add an entry to elapt dictionary
    finally:
        pass

  print (f"Notificação enviada {email_addresses} (len(html):{len(html)}).")
  clts.elapt[f"After sending email"] = clts.deltat(tstart)        # add an entry to elapt dictionary
else:
  print(f"Tstamp not included to send emails ({horaemail}).")
  clts.listtimes()

# Dumping clts.listtimes()
print (f"dumping clts.listtimes() to {script.replace(".py", "_run.json")}")  
if enviro!='render':
  now=str(datetime.datetime.now())[:19]
  with open(f"{script.replace(".py", f"_{now.replace(":","_")}_run.html")}", "w",  encoding="utf-8") as fh:
    fh.write(clts.listtimes())
else:
  with open(f"{script.replace(".py", "_run.html")}", "w") as fh:
    fh.write(clts.listtimes())

# Dumping execution time
print (f"dumping execution time to {script.replace(".py", "_run.json")}")  
with open(f"{script.replace(".py", "_run.json")}", "w") as fh:
  tend=clts.getts()
  fh.write (json.dumps({"tstart":tstart, "tend":tend}))
  print (f"{script.replace(".py", "_run.json")} created.")
