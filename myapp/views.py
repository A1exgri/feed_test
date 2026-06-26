from datetime import datetime
from django.http import HttpResponse
from .feed_task import build_yml, PRODUCTS, CATEGORIES


def yml_feed_view(request):
    generated_at = datetime.now()

    feed_xml = build_yml(
        products=PRODUCTS,
        categories=CATEGORIES,
        generated_at=generated_at
    )
    return HttpResponse(feed_xml, content_type='application/xml')
