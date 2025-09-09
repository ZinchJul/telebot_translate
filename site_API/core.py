from settings import SiteSettings
from site_API.utilis.site_api_handler import SiteApiInterface

site = SiteSettings()

url = "https://" + site.host_api

site_api = SiteApiInterface()

if __name__ == "__main__":
    site_api()