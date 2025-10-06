from utils.ws_client import start_task, wait_for_task, call_method
from desk.desk_client import FrankaAPI
import socket
import numpy as np


class TestException(Exception):
    pass


def unlock_brakes(ip, user, pwd, db, db_port):
    try:
        with FrankaAPI(ip, user, pwd, db, db_port) as api:
            api.unlock_brakes()
            return True
    except socket.error:
        print(
            "Socket error, possibly no host with IP: ",
            ip,
            ", user: ",
            user,
            " and password: ",
            pwd,
        )
        return False


def lock_brakes(ip, user, pwd, db, db_port):
    try:
        with FrankaAPI(ip, user, pwd, db, db_port) as api:
            api.lock_brakes()
            return True
    except socket.error as e:
        print(e)
        print(
            "Socket error, possibly no host with IP: ",
            ip,
            ", user: ",
            user,
            " and password: ",
            pwd,
        )
        return False


def activate_fci(ip, user, pwd, db, db_port):
    try:
        with FrankaAPI(ip, user, pwd, db, db_port) as api:
            return api.activate_fci()
    except socket.error as e:
        print(e)
        print(
            "Socket error, possibly no host with IP: ",
            ip,
            ", user: ",
            user,
            " and password: ",
            pwd,
        )


def deactivate_fci(ip, user, pwd, db, db_port):
    try:
        with FrankaAPI(ip, user, pwd, db, db_port) as api:
            return api.deactivate_fci()
    except socket.error as e:
        print(e)
        print(
            "Socket error, possibly no host with IP: ",
            ip,
            ", user: ",
            user,
            " and password: ",
            pwd,
        )


def msg_error(assertion, test, msg, rtn):
    if assertion is False:
        print("Error during test: " + test)
        print(rtn)
        raise TestException(msg)


if __name__ == "__main__":
    ip = "192.168.3.200"
    port = 27005
    user = "Abdalla@AIRoCA"
    password = "airoca@123"

    unlock_brakes(ip=ip, user=user, pwd=password, db_port=port)
    input("Press key to confirm unlock succeed.")
    activate_fci(ip=ip, user=user, pwd=password, db_port=port)

    q_g = [
        np.array(
            [0.303584, -0.648212, 0.649549, -2.15934, 0.418512, 1.53807, 0.766482]
        ),
        np.array(
            [-0.195319, -0.447499, 0.0966129, -2.34595, -0.247264, 2.01693, 0.456673]
        ),
    ]
    robot = "127.0.0.1"
    for q in q_g:
        response = call_method(robot, 12000, "get_state")
        print("positon before move" + str(response["result"]["q"]))
        response = start_task(
            robot, "MoveToJointPose", parameters={"parameters": {"q_g": q.tolist()}}
        )
        print("respone for start task: " + str(response))
        response = wait_for_task(robot, response["result"]["task_uuid"])
        print("response for wait for task: " + str(response))
        response = call_method(robot, 12000, "get_state")
        print("positon after move" + str(response["result"]["q"]))

        q_now = np.asarray(response["result"]["q"])
        q_diff = np.linalg.norm(q - q_now)
        msg_error(
            float(q_diff) < 0.1,
            "test_controllers",
            "Goal pose and actual pose are too far apart.",
            response,
        )

    deactivate_fci(ip=ip, user=user, pwd=password, db_port=port)
    lock_brakes(ip=ip, user=user, pwd=password, db_port=port)
