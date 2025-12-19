import requests
import xml.etree.ElementTree as ET
from urllib.parse import urlparse
import socket
import threading

class CloudScannerEngine:
    """
    Implements logic from CloudBrute, S3Scanner, and s3-tko.
    """
    def __init__(self, logger_callback=None):
        self.log = logger_callback or print
        self.user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        self.headers = {'User-Agent': self.user_agent}

    def generate_mutations(self, keyword):
        """CloudBrute logic: Generate bucket permutations"""
        mutations = [keyword]
        suffixes = ['-dev', '-test', '-prod', '-staging', '-backup', '123', '2024', '-bucket', '_data']
        prefixes = ['dev-', 'test-', 'prod-', 'backup-']
        
        for s in suffixes:
            mutations.append(f"{keyword}{s}")
        for p in prefixes:
            mutations.append(f"{p}{keyword}")
        return mutations

    def check_bucket_perms(self, bucket_url):
        """S3Scanner logic: Check for open/read/write"""
        try:
            # 1. Check HEAD (Existence)
            r = requests.head(bucket_url, headers=self.headers, timeout=3)
            status = r.status_code
            
            if status == 404:
                return "not_found"
            
            # 2. Check GET (List Objects - READ)
            r_get = requests.get(bucket_url, headers=self.headers, timeout=3)
            if r_get.status_code == 200 and 'ListBucketResult' in r_get.text:
                if '<Contents>' in r_get.text:
                    return "public_read_full" # Dangerous
                return "public_read_empty"
            elif r_get.status_code == 403:
                return "private_exist"
            
            return f"unknown_{status}"
            
        except Exception as e:
            return "error"

    def check_takeover(self, bucket_url):
        """s3-tko logic: Check for NoSuchBucket on resolving domains"""
        try:
            domain = urlparse(bucket_url).netloc
            # Basic DNS check (if it resolves)
            try:
                socket.gethostbyname(domain)
            except socket.gaierror:
                return False # Domain doesn't exist, can't takeover easily unless registering domain

            r = requests.get(bucket_url, headers=self.headers, timeout=3)
            if r.status_code == 404 and "NoSuchBucket" in r.text:
                return True
            return False
        except:
            return False
