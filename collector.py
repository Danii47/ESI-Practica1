import psutil
import psycopg2
import time
import os
from datetime import datetime

DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")
DB_HOST = os.getenv("DB_HOST")

def get_db_connection():
  while True:
    try:
      conn = psycopg2.connect(
        dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST
      )
      return conn
    except psycopg2.OperationalError:
      print("Esperando la conexión a la base de datos...")
      time.sleep(5)

def collect_and_insert(conn):
  cursor = conn.cursor()
  
  cpu_percent = psutil.cpu_percent(interval=1)
  
  disk = psutil.disk_usage('/hostfs')
  disk_free_gb = disk.free / (1024 ** 3)
  
  ram = psutil.virtual_memory()
  swap = psutil.swap_memory()
  
  net = psutil.net_io_counters()
  
  process_count = len(psutil.pids())
  load_avg = os.getloadavg()[0] if hasattr(os, 'getloadavg') else 0.0
  
  uptime_seconds = int(time.time() - psutil.boot_time())

  query = """
    INSERT INTO metrics 
    (cpu_percent, disk_free_gb, ram_used_percent, net_tx_bytes, net_rx_bytes, 
      process_count, load_avg_1m, swap_used_percent, uptime_seconds)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
  """
  values = (
    cpu_percent, disk_free_gb, ram.percent, net.bytes_sent, net.bytes_recv,
    process_count, load_avg, swap.percent, uptime_seconds
  )
  
  cursor.execute(query, values)
  
  delete_query = "DELETE FROM metrics WHERE timestamp < NOW() - INTERVAL '30 days';"
  cursor.execute(delete_query)
  
  conn.commit()
  cursor.close()
  print(f"[{datetime.now()}] Métricas guardadas correctamente.")

def main():
    print("Iniciando recolector de métricas...")
    conn = get_db_connection()
    
    while True:
      try:
        collect_and_insert(conn)
      except Exception as e:
        print(f"Error con la recoleccion: {e}")
        conn = get_db_connection() 
          
      time.sleep(180) 

if __name__ == "__main__":
  main()