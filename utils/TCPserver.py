import socket
import threading
import time

class TCPServer(object):

    def __init__(self, port=5000, address='localhost'):
        self.connection = False
        self.sock_connection = None
        self.socket_ = None
        self.client_address = None
        self.data_recv = ''
        self.data_send = ''
        self.port = port
        self.address = address
    
    def serverRespondCallback(self, resp):
        pass

    def setServerRespondCallback(self, serverRespondCallback):
        self.serverRespondCallback = serverRespondCallback

    def server_handler(self):
        while not self.isClose:
            self.receive()

            if not self.connection:
                self.socket_connect()
            else:
                self.serverRespondCallback(self.data_recv)

    def socket_create(self):
        server_address = (self.address,self.port)
        self.socket_ = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        self.socket_.bind(server_address)
        self.socket_.listen(1)
        self.isClose = False

        print("tcp server socket create success")

    def socket_connect(self):
        while not self.connection and not self.isClose:
            try:
                print("waiting for client connection")
                self.sock_connection, self.client_address = self.socket_.accept()
                self.connection = True
                print("client connected")
            except socket.error as e:
                self.connection = False
                
    def receive(self):
        try:
            self.data_recv = self.sock_connection.recv(1024)
            self.data_recv = self.data_recv.decode('utf-8')
            if self.data_recv == '':
                self.connection = False
        except:
            self.connection = False

    def send(self,data_send):
        try:
            data_send = str(data_send)
            if self.connection == True:
                data_send = data_send.encode('utf-8')
                self.sock_connection.sendall(data_send)
        except socket.error:
            self.connection = False 
        
    def close(self):
        self.socket_.close()
        self.isClose = True
        print("tcp server close")
    
    def start(self):
        self.socket_create()
        if not self.isClose:
            print("tcp server start")
            self.main = threading.Thread(target=self.server_handler, name="server_main")
            self.main.daemon = True
            self.main.start()

# def callback(data):
#     print(type(data))

# server = TCPServer()
# server.setServerRespondCallback(callback)
# server.start()

# while True:
#     # server.send("asdfasdf")
#     time.sleep(0.1)