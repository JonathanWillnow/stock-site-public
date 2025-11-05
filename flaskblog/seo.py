from flask import url_for, current_app
import datetime
import os
from xml.etree.ElementTree import Element, SubElement, tostring
from xml.dom import minidom

def generate_sitemap():
    """
    Dynamically generates a sitemap.xml file based on the registered routes.
    """
    # Create the root element
    urlset = Element('urlset')
    urlset.set('xmlns', 'https://www.sitemaps.org/schemas/sitemap/0.9')
    
    # Base URL of the site
    base_url = 'https://besteaktien.net'
    
    # Current date for lastmod
    today = datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S+00:00')
    
    # Static routes to include
    static_routes = [
        {'url': '/', 'priority': '1.00', 'changefreq': 'daily'},
        {'url': '/tools/', 'priority': '0.80', 'changefreq': 'weekly'},
        {'url': '/ideen', 'priority': '0.80', 'changefreq': 'weekly'},
        {'url': '/baqs_hist', 'priority': '0.70', 'changefreq': 'monthly'},
        {'url': '/baqs_wp', 'priority': '0.80', 'changefreq': 'monthly'},
        {'url': '/baqs_kennzahlen', 'priority': '0.70', 'changefreq': 'monthly'},
        {'url': '/portfolios', 'priority': '0.80', 'changefreq': 'weekly'},
        {'url': '/post/metrics_explained', 'priority': '0.70', 'changefreq': 'monthly'},
        {'url': '/post/FamaFrenchModel', 'priority': '0.70', 'changefreq': 'monthly'},
        {'url': '/disclaimer', 'priority': '0.60', 'changefreq': 'yearly'},
        {'url': '/about', 'priority': '0.60', 'changefreq': 'yearly'},
    ]
    
    # Add each route to the sitemap
    for route in static_routes:
        url = SubElement(urlset, 'url')
        loc = SubElement(url, 'loc')
        loc.text = f"{base_url}{route['url']}"
        lastmod = SubElement(url, 'lastmod')
        lastmod.text = today
        changefreq = SubElement(url, 'changefreq')
        changefreq.text = route['changefreq']
        priority = SubElement(url, 'priority')
        priority.text = route['priority']
    
    # Convert to pretty XML
    rough_string = tostring(urlset, 'utf-8')
    reparsed = minidom.parseString(rough_string)
    pretty_xml = reparsed.toprettyxml(indent="  ")
    
    # Save to file
    sitemap_path = os.path.join(current_app.root_path, 'static', 'seo', 'sitemap.xml')
    with open(sitemap_path, 'w', encoding='utf-8') as f:
        f.write(pretty_xml)
    
    return pretty_xml

def update_sitemap_route():
    """
    Function to be called from a route to update the sitemap
    """
    xml_content = generate_sitemap()
    return xml_content
