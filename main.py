from djitellopy import Tello
import threading
import time
import pygame

def deadzone(value, threshold=0.15):
    if abs(value) < threshold:
        return 0
    return value

def scale_axis(value):
    return int(value * 100)


tello = Tello()

tello.connect()
print("bateria:", tello.get_battery())

# Video streaming

tello.streamon()
streaming = True
frame_read = tello.get_frame_read()
import cv2

def video_loop():
    while streaming:
        frame = frame_read.frame
        cv2.imshow("Tello", frame)
        
        # Break the loop if 'q' is pressed
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break


video_thread = threading.Thread(target=video_loop)
video_thread.start()


#------------

#Mando


pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:
    raise Exception("No se detectó ningún joystick")

joystick = pygame.joystick.Joystick(0)
joystick.init()
print("Joystick:", joystick.get_name())




running = True
is_flying = False

while running:

    # Eventos (botones)
    for event in pygame.event.get():

        if event.type == pygame.JOYBUTTONDOWN:

            # Botón A
            if event.button == 0 and not is_flying:
                print("Despegando...")
                tello.takeoff()
                is_flying = True

            # Botón B
            elif event.button == 1 and is_flying:
                print("Aterrizando...")
                tello.land()
                is_flying = False

            # Boton Start
            elif event.button == 7:
                print("Saliendo...")
                tello.streamoff()
                streaming = False
                video_thread.join()
                running = False

    # Control de sticks
    pygame.event.pump()

    left_x  = deadzone(joystick.get_axis(0))
    left_y  = deadzone(joystick.get_axis(1))
    right_x = deadzone(joystick.get_axis(2))
    right_y = deadzone(joystick.get_axis(3))

    lr = scale_axis(left_x)      # izquierda / derecha
    fb = scale_axis(-left_y)     # adelante / atrás
    yaw = scale_axis(right_x)    # girar
    ud = scale_axis(-right_y)    # subir / bajar

    if is_flying:
        tello.send_rc_control(
            lr,
            fb,
            ud,
            yaw
        )

    pygame.time.wait(50)










