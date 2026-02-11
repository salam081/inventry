# from django.apps import AppConfig


# class SampleConfig(AppConfig):
#     default_auto_field = 'django.db.models.BigAutoField'
#     name = 'sample'
    
    
    
# apps.py
from django.apps import AppConfig

class PosConfig(AppConfig):  # Replace 'PosConfig' with your app config name
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'sample'

    def ready(self):
        import sample.signals  # Replace 'pos' with your app name
    