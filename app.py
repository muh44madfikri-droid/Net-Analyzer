import streamlit as st
import speedtest
import pandas as pd
import socket
import psutil
import time
from scapy.all import ARP, Ether, srp, conf

# Konfigurasi Halaman
st.set_page_config(
    page_title="NetworkWZone Utility",
    page_icon="🌐",
    layout="wide"
)

# Custom CSS agar tampilan lebih modern (Dark Mode Friendly)
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stMetric {
        background-color: #1f2937;
        padding: 15px;
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

def get_network_info():
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    gateways = psutil.net_if_addrs()
    return hostname, local_ip, gateways

# Sidebar Navigation
st.sidebar.title("NetAnalyzer FikriM Tech")
st.sidebar.markdown("---")
menu = st.sidebar.radio("Menu Utama", ["Dashboard", "Speedtest", "Device Scanner", "Interface Settings"])

# --- HALAMAN DASHBOARD ---
if menu == "Dashboard":
    st.title("📊 Network Dashboard")
    hostname, local_ip, _ = get_network_info()
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Hostname", hostname)
    col2.metric("Local IP", local_ip)
    col3.metric("OS System", "Ubuntu Linux")

    st.subheader("System Resources")
    cpu_usage = psutil.cpu_percent()
    ram_usage = psutil.virtual_memory().percent
    
    col_a, col_b = st.columns(2)
    col_a.write(f"CPU Usage: {cpu_usage}%")
    col_a.progress(cpu_usage / 100)
    col_b.write(f"RAM Usage: {ram_usage}%")
    col_b.progress(ram_usage / 100)

# --- HALAMAN SPEEDTEST ---
elif menu == "Speedtest":
    st.title("🚀 Internet Speed Test")
    st.info("Menggunakan server Speedtest.net terdekat.")
    
    if st.button("Jalankan Uji Kecepatan"):
        with st.spinner("Menghubungkan ke server..."):
            try:
                s = speedtest.Speedtest()
                s.get_best_server()
                
                st.write("📊 *Sedang menguji Download...*")
                download_speed = s.download() / 1_000_000
                
                st.write("📊 *Sedang menguji Upload...*")
                upload_speed = s.upload() / 1_000_000
                
                ping = s.results.ping

                # Hasil dalam bentuk Metric
                res1, res2, res3 = st.columns(3)
                res1.metric("DOWNLOAD", f"{download_speed:.2f} Mbps", delta_color="normal")
                res2.metric("UPLOAD", f"{upload_speed:.2f} Mbps")
                res3.metric("PING", f"{ping} ms")

                # Grafik Batang
                chart_data = pd.DataFrame({
                    'Metric': ['Download', 'Upload'],
                    'Speed (Mbps)': [download_speed, upload_speed]
                })
                st.bar_chart(data=chart_data, x='Metric', y='Speed (Mbps)')
                
            except Exception as e:
                st.error(f"Gagal melakukan speedtest: {e}")

# --- HALAMAN DEVICE SCANNER ---
elif menu == "Device Scanner":
    st.title("🔍 Local Network Discovery")
    st.warning("Gunakan format CIDR. Contoh: `192.168.1.0/24` atau `192.168.88.0/24`")
    
    target_ip = st.text_input("Target IP Range", "192.168.1.0/24")
    timeout_val = st.slider("Timeout (detik)", 1, 5, 2)

    if st.button("Mulai Scanning"):
        with st.spinner(f"Memindai perangkat di {target_ip}..."):
            try:
                # Membuat paket ARP
                arp = ARP(pdst=target_ip)
                ether = Ether(dst="ff:ff:ff:ff:ff:ff")
                packet = ether/arp

                # Mengirim paket (Membutuhkan Sudo/Root di Ubuntu)
                result = srp(packet, timeout=timeout_val, verbose=0)[0]

                clients = []
                for sent, received in result:
                    clients.append({'IP Address': received.psrc, 'MAC Address': received.hwsrc.upper()})

                if clients:
                    st.success(f"Ditemukan {len(clients)} perangkat aktif.")
                    df = pd.DataFrame(clients)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.error("Tidak ada perangkat yang merespons. Pastikan Anda menjalankan aplikasi dengan 'sudo'.")
            
            except PermissionError:
                st.error("❌ Permission Denied! Anda harus menjalankan Streamlit dengan 'sudo' untuk fitur scanning.")
            except Exception as e:
                st.error(f"Terjadi kesalahan: {e}")

# --- HALAMAN INTERFACE ---
elif menu == "Interface Settings":
    st.title("🔌 Network Interfaces")
    # Menampilkan interface yang tersedia di Ubuntu
    st.write("Daftar interface yang terdeteksi di sistem Anda:")
    if_addrs = psutil.net_if_addrs()
    for interface_name, addrs in if_addrs.items():
        st.subheader(f"Interface: {interface_name}")
        for addr in addrs:
            st.text(f"  - Family: {str(addr.family)} | Address: {addr.address}")

# --- BARIS TERAKHIR FILE APP.PY ---

# st.sidebar.markdown("---")
# st.sidebar.markdown(
#     """
#     <div style='text-align: center;'>
#         <p style='font-size: 0.8rem; color: #888;'>
#             <b>NetworkWZone Utility</b><br>
#             Managed by Muhamad Fikri<br>
#             © 2026 Admin Network | Ubuntu 25.10
#         </p>
#     </div>
#     """,
#     unsafe_allow_html=True
# )

# --- SETELAH st.set_page_config ---

footer_html = """
    <style>
    .footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: #0e1117;
        color: #555;
        text-align: center;
        padding: 5px;
        font-size: 12px;
        border-top: 1px solid #1f2937;
        z-index: 99;
    }
    </style>
    <div class="footer">
        <p>Network Utility v1.0 | Dashboard for MikroTik & Ruijie by Muhamad Fikri</p>
    </div>
"""
st.markdown(footer_html, unsafe_allow_html=True)