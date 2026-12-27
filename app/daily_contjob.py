# Author: Ala Rmida
from app.agents.reportAgent import reportAgent
from django.core.mail import EmailMessage
from app.models import Device
from datetime import datetime

def send_report(): 
    """
    Sends a daily report email with a CSV file attachment containing sensor values.

    Returns:
        None
    """
    device = Device.objects.all()[0]
    if device.is_inited :
        file_name = reportAgent.get_sensor_value_by_date()
        today = datetime.now().strftime("%m/%d/%Y")
        today_file = datetime.now().strftime("%m%d%Y")
        with open(file_name) as f :
            mail = EmailMessage(
                                    'DAILLY REPORT UNIT ' + device.deviceId,
                                    'In the attached files the dailly report for {}'.format(today),
                                    'reports@example.com',
                                    ["operator@example.com","maintenance@example.com"],
                                )
            mail.attach(today_file+".csv", f.read(), 'text/csv')
            mail.send()
        f.close()
        
    
