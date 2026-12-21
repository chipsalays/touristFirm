"""Gunicorn configuration for production."""

import os
import multiprocessing

# Server socket
bind = "0.0.0.0:" + os.environ.get("PORT", "8000")
timeout = 120
keepalive = 5

# Workers
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "gthread"
threads = 4

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"
