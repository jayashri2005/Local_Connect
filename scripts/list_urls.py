import os
import django
from django.urls import get_resolver

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'localconnect.settings')
django.setup()

resolver = get_resolver()

def list_patterns(patterns, prefix=''):
    for p in patterns:
        try:
            pattern = prefix + str(p.pattern)
        except Exception:
            pattern = prefix + '<unprintable>'
        if hasattr(p, 'url_patterns'):
            list_patterns(p.url_patterns, prefix=pattern)
        else:
            print(pattern)

list_patterns(resolver.url_patterns)
