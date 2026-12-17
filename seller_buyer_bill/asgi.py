"""
ASGI config for seller_buyer_bill project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'seller_buyer_bill.settings')

application = get_asgi_application()
