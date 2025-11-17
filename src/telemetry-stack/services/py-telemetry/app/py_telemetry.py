import os, re, time, socket, subprocess, logging
from datetime import datetime
import influxdb_client
from influxdb_client.client.write_api import SYNCHRONOUS, Point

####Logging Config
logging.basicConfig(
    format="{asctime} - {levelname} - {message}",
    style="{",
    datefmt="%Y-%m-%d %H:%M",
    level=logging.DEBUG,
    handlers=[logging.StreamHandler(sys.stdout)]
)                                                                                                       #Format: 025-11-12 14:49 - DEBUG

logger = logging.getLogger('telemetry')

token_file = os.getenv("INFLUX_TOKEN_FILE")                                                              #should equal: /etc/influxdb2/influx-config/influx-configs.json
url=os.getenv("INFLUX_URL")
org=os.getenv("INFLUX_ORG")
bucket=os.getenv("INFLUX_BUCKET")

destination=os.get("DESTINATION")
src_host = os.getenv(socket.gethostname())

####Get Influx API token from file path
token = get_token(token_file)

#### Configure InfluxDB API client 
client= influxdb_client.InfluxDBClient(url=url,token=token, org=org)  
write = client.write_api(write_options=WriteOptions(batch_size=5000, flush_interval=1000))              ##Async batch operations to reduce network overhead, flush_interval the time to wait at most 1 sec between operations


####Regex library for STDOUT
R_LOSS = re.compile(r'(\d+)\s+packets transmitted,\s+(\d+)\s+(?:packets\s+)?received,.*?([\d.]+)%\s*packet loss', re.I)
R_RTT  = re.compile(r'(?:rtt|round-trip)\s+[^=]*=\s*([\d.]+)/([\d.]+)/([\d.]+)(?:/([\d.]+))?\s*ms', re.I)

#####Open file with influxDB token to write to influx
def get_token(file_path:str):
    try:
        with open('file_path', 'r') as file:
        data = json.load(file)
        logger.info("InfluxDB token retrieved...")
        return data[token]
    except Exception as error:
        logger.error(f'Error reading token from file: {e}')

####Run shell commands to run
def shell(cmd: list[str]) -> str:
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout

####Run ping - 5 ping samples to look at for averages
def ping_stats(dest:str, count:int = 5):
    out = shell(['ping','-c',str(count), "-n",dest]) #ping -c <count> -n <destination>
    loss_pct, avg_ms = None, None
    m = R_LOSS.search(out) 
    if m:
        tx, rx, loss = int(m.group(1)),int(m.group(2)),float(m.group(3))
        loss_pct = loss
    m = R_RTT.search(out)
    if m:
        avg_ms = float(m.group(2))
    return avg_ms, loss_pct

####Run traceroute - no hostname, 1 probe per hop, wait max 2s, max 30 hops
def hop_count(dest:str):
    out = shell(["traceroute",'-n','-q','1','-w', '2', '-m', '30', dest])
    hops = 0
    for line in out.splitlines():
        line= line.strip()
        if not line or not line[0].isdigit():
            continue
        try:
            n = int(line.split()[0])
            hops = max(hops,n)                                                                      #Picks highest
            logger.info(f'Hops={hops}')
        except ValueError as e:
            logger.error(f'Error parsing traceroute: {e}')
            pass
    return hops or None

####Parent function for metrics
def measure(dest:str):
    latency_ms, loss_pct = ping_stats(destination)
    logger.info(f"latency={latency_ms}, loss={loss_pct}")
    hops = hop_count(dest)
    logger.info(f"hops={hops}")
    return latency_ms,loss_pct, hops

####Write data to InfluxDB
def write_data(latency_ms, loss_pct, hops,):
    p = client.Point("network-telemetry")
        .tag("src_host", src_host)
        .tag("dest-fqdn", destination)
        .field("latency_ms", float(latency_ms) if latency_ms is not None else None)                  #If none, field ommitted and missing value will be represented as gap
        .field("packet_loss_pct", float(loss_pct) if loss_pct is not None else None)
        .field("hop_count", float(hops) if hops is not None else None)
        .time(datetime.utcnow())                                                                     #Default is utc
    try:
        write.write(bucket=bucket, org=org, record=p) 
        logger.info("Metrics written to influx DB!")
    except Exception as error:
        logger.error(f'Error writing to InfluxDB {e}')

if __name__ == "__main__":
    while True:
        try:
            latency_ms, loss_pct, hops = measure(destination)
            write_data(latency_ms,loss,hops)
        except Exception as error:
            logger.error(f'Error with Py-Telemetry Service: {e}')\
        time.sleep(30)
