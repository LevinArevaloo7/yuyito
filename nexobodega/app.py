from login import ventana_login, SMTP_CONF
import utils, db

def main():
    SMTP_CONF['enabled'] = True  
    SMTP_CONF['host'] = 'smtp.gmail.com'
    SMTP_CONF['port'] = 587
    SMTP_CONF['user'] = ''  
    SMTP_CONF['password'] = ''  
    SMTP_CONF['from_addr'] = SMTP_CONF['user']

    ventana_login()

if __name__ == '__main__':
    main()