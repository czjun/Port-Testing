import socket
import threading
from datetime import datetime
from queue import Queue

class PortScanner:
    def __init__(self, target_ip, start_port=1, end_port=30000, max_threads=100, timeout=1.0):
        self.target_ip = target_ip
        self.start_port = start_port
        self.end_port = end_port
        self.max_threads = max_threads
        self.timeout = timeout
        self.open_ports = []
        self.lock = threading.Lock()
        self.scanned_ports = 0
        self.total_ports = end_port - start_port + 1

    def scan_port(self, port):
        """扫描单个端口"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(self.timeout)
                result = s.connect_ex((self.target_ip, port))
                if result == 0:
                    with self.lock:
                        self.open_ports.append(port)
        except socket.timeout:
            pass
        except Exception as e:
            pass
        finally:
            with self.lock:
                self.scanned_ports += 1
                if self.scanned_ports % 100 == 0 or self.scanned_ports == self.total_ports:
                    self.print_progress()

    def print_progress(self):
        """打印扫描进度"""
        progress = (self.scanned_ports / self.total_ports) * 100
        print(f"\r扫描进度: {self.scanned_ports}/{self.total_ports} ({progress:.1f}%)", end="")
        if self.scanned_ports == self.total_ports:
            print()

    def worker(self, port_queue):
        """工作线程函数"""
        while not port_queue.empty():
            port = port_queue.get()
            self.scan_port(port)
            port_queue.task_done()

    def run_scan(self):
        """执行端口扫描"""
        print(f"开始扫描 {self.target_ip} 的端口 (从 {self.start_port} 到 {self.end_port})...")
        print(f"扫描开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"线程数: {self.max_threads}, 超时: {self.timeout}秒")
        print("-" * 60)

        port_queue = Queue()
        for port in range(self.start_port, self.end_port + 1):
            port_queue.put(port)

        threads = []
        for _ in range(self.max_threads):
            thread = threading.Thread(target=self.worker, args=(port_queue,))
            thread.start()
            threads.append(thread)

        # 等待所有线程完成
        port_queue.join()
        for thread in threads:
            thread.join()

        # 显示结果
        print("\n扫描结果:")
        print("-" * 60)
        print(f"开放的端口总数: {len(self.open_ports)}")
        if self.open_ports:
            print(f"开放的端口: {sorted(self.open_ports)}")
            # 检查常见游戏端口
            common_ports = {25565: "Minecraft Java版", 19132: "Minecraft 基岩版"}
            for port in self.open_ports:
                if port in common_ports:
                    print(f"注意: 端口 {port} 是 {common_ports[port]} 的默认端口")
        print("-" * 60)
        print(f"扫描完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def main():
    # 配置参数
    target_ip = "***.***.**.**"  # 替换为目标IP
    start_port = 1
    end_port = 30000
    max_threads = 200  # 可根据网络情况调整
    timeout = 0.5  # 秒，可根据网络情况调整

    # 创建扫描器并执行扫描
    scanner = PortScanner(
        target_ip=target_ip,
        start_port=start_port,
        end_port=end_port,
        max_threads=max_threads,
        timeout=timeout
    )
    scanner.run_scan()

if __name__ == "__main__":
    main()