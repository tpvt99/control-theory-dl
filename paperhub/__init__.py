# Use the OS certificate store for HTTPS (still fully verified). Needed behind TLS-inspecting
# proxies (e.g. corporate Netskope) whose CA is trusted by the system but not by certifi.
try:
    import truststore
    truststore.inject_into_ssl()
except ImportError:
    pass
