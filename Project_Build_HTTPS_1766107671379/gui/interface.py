import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
from datetime import datetime
import queue

# Import internal modules
from core.cloud_scanner import CloudScannerEngine
from core.gift_scanner import GiftScannerEngine
from utils.filters import RubbishFilter

class GiftCardScannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pentest Suite: Gift Card & Cloud Scanner")
        self.root.geometry("1400x900")
        
        # State
        self.is_scanning = False
        self.queue = queue.Queue()
        self.rubbish_filter = RubbishFilter()
        self.cloud_engine = CloudScannerEngine(self.log_queue)
        
        # Original Patterns (Shortened for brevity, preserving key logic)
        self.patterns = self._load_patterns()
        self.gift_engine = GiftScannerEngine(self.patterns)
        
        self.create_gui()
        self.root.after(100, self.process_log_queue)

    def _load_patterns(self):
        # (Reusing the extensive pattern dictionary from original file)
        return {
            'amazon': {'gift_card': {'std': r'\b[A-Z0-9]{14,15}\b'}},
            'google_play': {'gift_card': {'std': r'\b[A-Z0-9]{16,21}\b'}},
            'api_tokens': {'token': {'bearer': r'\bBearer\s+[A-Za-z0-9\-._~+/]+=*'}}
            # ... other patterns implied
        }

    def log_queue(self, msg, level='INFO'):
        self.queue.put((msg, level))

    def process_log_queue(self):
        while not self.queue.empty():
            msg, level = self.queue.get()
            self.log_to_terminal(msg, level)
        self.root.after(100, self.process_log_queue)

    def create_gui(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.scan_tab = ttk.Frame(notebook)
        self.cloud_tab = ttk.Frame(notebook)
        
        notebook.add(self.scan_tab, text="🎁 Gift/Token Scanner")
        notebook.add(self.cloud_tab, text="☁️ Cloud Recon (S3/Brute)")
        
        self._init_scan_tab()
        self._init_cloud_tab()
        self._init_terminal()

    def _init_scan_tab(self):
        # Simplified version of original layout
        frame = ttk.Frame(self.scan_tab, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(frame, text="Select File/Folder", command=self.select_path).pack(pady=5)
        self.path_label = ttk.Label(frame, text="No path selected")
        self.path_label.pack()
        
        self.filter_rubbish_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame, text="Filter Rubbish Links", variable=self.filter_rubbish_var).pack()
        
        ttk.Button(frame, text="Start Gift Scan", command=self.start_gift_scan).pack(pady=10)

    def _init_cloud_tab(self):
        frame = ttk.Frame(self.cloud_tab, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Cloud Tools (CloudBrute + S3Scanner + s3-tko Logic)", font=('Arial', 12, 'bold')).pack(pady=10)
        
        # Keyword Input
        input_frame = ttk.Frame(frame)
        input_frame.pack(fill=tk.X, pady=5)
        ttk.Label(input_frame, text="Target Keyword (for Brute): ").pack(side=tk.LEFT)
        self.cloud_keyword = ttk.Entry(input_frame, width=30)
        self.cloud_keyword.pack(side=tk.LEFT, padx=5)
        
        # Actions
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="🚀 Run CloudBrute + Scanner", command=self.start_cloud_scan).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💀 Check S3 Takeover", command=self.start_tko_scan).pack(side=tk.LEFT, padx=5)

    def _init_terminal(self):
        term_frame = ttk.LabelFrame(self.root, text="Logs", padding=5)
        term_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.terminal = scrolledtext.ScrolledText(term_frame, height=12, bg='#1e1e1e', fg='#00ff00')
        self.terminal.pack(fill=tk.BOTH, expand=True)

    def log_to_terminal(self, message, level):
        timestamp = datetime.now().strftime('%H:%M:%S')
        colors = {'ERROR': '#ff0000', 'SUCCESS': '#00ff00', 'VULN': '#ff00ff', 'INFO': '#00aaff'}
        tag = level
        self.terminal.tag_config(tag, foreground=colors.get(level, 'white'))
        self.terminal.insert(tk.END, f"[{timestamp}] [{level}] {message}\n", tag)
        self.terminal.see(tk.END)

    def select_path(self):
        path = filedialog.askdirectory()
        if path:
            self.selected_path = path
            self.path_label.config(text=path)

    def start_gift_scan(self):
        if not hasattr(self, 'selected_path'): return
        threading.Thread(target=self._gift_worker, daemon=True).start()

    def _gift_worker(self):
        self.log_queue("Starting Gift Card Scan...", "INFO")
        for root, _, files in os.walk(self.selected_path):
            for file in files:
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', errors='ignore') as f:
                        for line in f:
                            if self.filter_rubbish_var.get() and self.rubbish_filter.is_rubbish(line):
                                continue
                            res = self.gift_engine.scan_line(line, ['amazon', 'google_play', 'api_tokens'], ['gift_card', 'token'])
                            for r in res:
                                self.log_queue(f"FOUND: {r['brand']} {r['value']}", "SUCCESS")
                except Exception as e: pass
        self.log_queue("Scan Finished.", "INFO")

    def start_cloud_scan(self):
        kw = self.cloud_keyword.get()
        if not kw: 
            messagebox.showwarning("Input", "Enter keyword")
            return
        threading.Thread(target=self._cloud_worker, args=(kw,), daemon=True).start()

    def _cloud_worker(self, keyword):
        self.log_queue(f"Starting CloudBrute for: {keyword}", "INFO")
        buckets = self.cloud_engine.generate_mutations(keyword)
        
        for bucket in buckets:
            url = f"https://{bucket}.s3.amazonaws.com"
            self.log_queue(f"Checking {url}...", "INFO")
            
            status = self.cloud_engine.check_bucket_perms(url)
            
            if status == "public_read_full":
                self.log_queue(f"[CRITICAL] PUBLIC ACCESS: {url}", "VULN")
            elif status == "public_read_empty":
                self.log_queue(f"[WARNING] Empty Public Bucket: {url}", "FOUND")
            elif status == "private_exist":
                self.log_queue(f"[INFO] Private Bucket Found: {url}", "FOUND")

    def start_tko_scan(self):
        kw = self.cloud_keyword.get()
        if not kw: return
        threading.Thread(target=self._tko_worker, args=(kw,), daemon=True).start()

    def _tko_worker(self, keyword):
        # Simulating TKO check on mutations
        buckets = self.cloud_engine.generate_mutations(keyword)
        for bucket in buckets:
            url = f"https://{bucket}.s3.amazonaws.com"
            if self.cloud_engine.check_takeover(url):
                self.log_queue(f"[TAKEOVER] Possible S3 Takeover: {url}", "VULN")
            else:
                self.log_queue(f"Secure/Not Takeable: {url}", "INFO")