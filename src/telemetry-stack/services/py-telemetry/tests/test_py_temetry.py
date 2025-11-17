import pytest
import py_telemetry


####Test ping parser- latency & losses
def test_ping(monkeypatch):
    sample ='''
    PING test.netflix.com (142.251.34.78): 56 data bytes
    64 bytes from 142.251.34.78: icmp_seq=0 ttl=116 time=5.539 ms
    64 bytes from 142.251.34.78: icmp_seq=1 ttl=116 time=5.494 ms
    64 bytes from 142.251.34.78: icmp_seq=2 ttl=116 time=13.054 ms
    64 bytes from 142.251.34.78: icmp_seq=3 ttl=116 time=12.973 ms
    64 bytes from 142.251.34.78: icmp_seq=4 ttl=116 time=13.184 ms

    --- google.com ping statistics ---
    5 packets transmitted, 5 packets received, 0.0% packet loss
    round-trip min/avg/max/stddev = 5.494/10.049/13.184/3.701 ms
    '''
    def faux_shell(cmd):
        return sample

    monkeypatch.setattr(py_telemetry, 'shell', faux_shell)

    latency_ms, packet_loss = py_telemetry.ping_stats('test.netflix.com', 5)

    assert latency_ms == 10.049
    assert packet_loss == 0.0

def test_invalid_ping(monkeypatch):
    sample = 'ping: cannot resolve fake.website.com: Unknown host'
    
    def faux_shell(cmd):
        return sample

    monkeypatch.setattr(py_telemetry, 'shell', faux_shell)

    latency_ms, packet_loss = py_telemetry.ping_stats('fake.website.com', 5)

    assert latency_ms is None
    assert packet_loss is None 

#####Test traceroute parser - hops
def test_hop_count(monkeypatch):
    sample= '''
    traceroute to test.netflix.com (142.250.68.78), 30 hops max, 52 byte packets
    1  192.168.4.1  3.391 ms
    2  192.168.254.254  2.213 ms
    3  47.156.128.1  4.212 ms
    4  184.19.246.128  3.878 ms
    5  45.52.201.242  4.665 ms
    6  45.52.201.135  25.329 ms
    '''

    def faux_shell(cmd):
        return sample

    monkeypatch.setattr(py_telemetry, 'shell', faux_shell)

    hops = py_telemetry.hop_count('test.netflix.com')

    assert hops == 6

def test_invalid_traceroute(monkeypatch):
    sample = '''
    traceroute: unknown host fake.website.com
    '''
    def faux_shell(cmd):
        return sample

    monkeypatch.setattr(py_telemetry, 'shell', faux_shell)

    hops = py_telemetry.hop_count('fake.website.com')

    assert hops is None

##Can write so many more functional tests here but you get the idea :D 



