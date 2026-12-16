import token

import requests
import json
import logging
from settings import TOKEN
from settings import LOG
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s',filename='main_py.log',filemode='w')

class YANDEX_DISK:
    base_url = 'https://cloud-api.yandex.net'

    def __init__(self, token):
        self.headers = {'Authorization': f'OAuth {token}'}

    def log_response_error(self, response, message:str):
        resp_body = response.json()
        logging.warning(message)
        logging.warning(f'response status code: {response.status_code}')
        logging.warning(f'error: {resp_body['error']}')
        logging.warning(f'description: {resp_body["description"]}')
        logging.warning(f'message: {resp_body["message"]}')

    def create_folder(self, folder_name):
        params = {'path': folder_name}
        if LOG:
            logging.info('call create_folder method')
            logging.info(f'folder name: {folder_name}')
            logging.info(f'sending put request on url: {self.base_url}/v1/disk/resources, params: {params}')
        response = requests.put(f'{self.base_url}/v1/disk/resources', headers=self.headers, params=params)
        if LOG:
            if response.status_code in {201,409}:
                logging.info(f'successful put folder name: {folder_name}')
                logging.info(f'response status code: {response.status_code}')
            else:
                self.log_response_error(response,f'failed to create folder name: {folder_name}')

        return response.status_code in {200,409}

    def upload_file(self, disk_path, file_data, file_name):
        params = {'path': f'{disk_path}/{file_name}', 'overwrite': True}
        if LOG:
            logging.info('call upload_file_from_computer method')
            logging.info(f'folder name for upload: {disk_path}')
            logging.info(f'sending get request on url: {self.base_url}/v1/disk/resources/upload, params: {params}')
        response = requests.get(f'{self.base_url}/v1/disk/resources/upload', headers=self.headers,params=params)
        if LOG:
            if response.status_code in {200, 409}:
                logging.info(f'successful get link for upload on path: {disk_path}')
                logging.info(f'response status code: {response.status_code}')
            else:
                self.log_response_error(response,f'failed to get link for upload to path: {disk_path}')

        if response.status_code in {200,409}:
           href = response.json()['href']
           if LOG:
               logging.info(f'got link for upload: {href}')
           put_response = requests.put(href, data= file_data)
           if LOG:
               if put_response.status_code in {201, 409}:
                   logging.info(f'successful upload file  on path: {disk_path}')
                   logging.info(f'response status code: {response.status_code}')
               else:
                   self.log_response_error(response, f'failed to upload file {file_name} on link {href}')

           return put_response.status_code in {201,409}

    def delete_folder(self, path):
        if LOG:
            logging.info('call delete_folder method')
            logging.info(f'resource: {path}')
            logging.info(f'sending delete request on url: {self.base_url}/v1/disk/resources, params: {params}')
        response = requests.delete(f'{self.base_url}/v1/disk/resources/{path}', headers=self.headers)
        if LOG:
            if response.status_code == 200:
                logging.info(f'successful delete resource: {path}')
                logging.info(f'response status code: {response.status_code}')
            else:
                self.log_response_error(response,f'failed to delete resource: {path}')
        return response.status_code == 200
    def get_resource_info(self, path, file_name):
        headers = self.headers
        headers['Accept'] = 'application/json'
        params = {'path': f'{path}'}
        if LOG:
            logging.info('call get_resource_info method')
            logging.info(f' trying to send get request on url: {self.base_url}/v1/disk/resources/, headers: {headers}, params: {params}')
        response = requests.get(f'{self.base_url}/v1/disk/resources', headers=headers,params=params)
        if LOG:
            if response.status_code == 200:
                logging.info(f'successful get info about: {path}')
                logging.info(f'response status code: {response.status_code}')
            else:
                self.log_response_error(response,f'failed to get info about {path}')
        if response.status_code == 200:
           data = response.json()
           if LOG:
                logging.info(f'trying to write file: {file_name}')
           with open(file_name, 'w',encoding='utf-8') as f:
               try:
                   json.dump(data, f, indent=4, ensure_ascii=False)
                   if LOG:
                       logging.info(f'successful write file: {file_name}')
               except OSError  as e:
                   if LOG:
                       logging.error(f'Failed to write file:{file_name}: %s', e, exc_info=True)
                   print(f"Не удалось записать файл: {file_name} ")
           return response.json()['size']
        else:
            if LOG:
                self.log_response_error(response,f'failed to get info about {path}')
            return 0



url = 'https://cataas.com/cat/says/Hello'
token =input('Введите токен для доступа к API яндекс диска\n')
picture_text = input('Введите текст картинки для получения изображения\n')
file_name = picture_text+'.jpg'
if LOG:
    logging.info(f'trying to get url: {url}')
response = requests.get(url)

if LOG:
    if response.status_code == 200:
        logging.info(f'successful get url: {url}')
        logging.info(f'response status code: {response.status_code}')
    else:
        logging.warning(f'failed to get url: {url}')
        logging.warning(f'response status code: {response.status_code}')
with open("HELLO.jpg", "wb") as f:
    f.write(response.content)

yandex_disk = YANDEX_DISK(token)
folder_name = 'PYAPI-164'
if yandex_disk.create_folder(folder_name):
    if yandex_disk.upload_file(folder_name,response.content,file_name):
        print(f'файл {file_name} успешно загружен на яндекс диск')
        size = yandex_disk.get_resource_info(f'{folder_name}/{file_name}', f'{picture_text}.json' )
        print('Не удалось получить информацию о размере загруженного файла' if size == 0 else f'Размер загруженного файла - {size} байт')



# See PyCharm help at https://www.jetbrains.com/help/pycharm/
