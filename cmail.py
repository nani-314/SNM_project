import smtplib
from email.message import EmailMessage

def send_mail(to, subject, body):
    server=smtplib.SMTP_SSL('smtp.gmail.com',465) #object creation for gmail server
    server.login('majjidurgamallesh4@gmail.com','bjzt lgip yewz mlfv') #login to email
    msg=EmailMessage()#email format object creation
    msg['FROM']='majjidurgamallesh4@gmail.com'
    msg['TO']=to
    msg['SUBJECT']=subject
    msg.set_content(body)
    server.send_message(msg)#mail sending
    server.close()#closing the server object
