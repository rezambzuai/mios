from desk.desk_client import FrankaAPI
import socket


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


def setup_env(ip, user, pwd, db, port):
    unlock_brakes(ip, user, pwd, db, port)
    input("Press key to confirm unlock succeed.")
    activate_fci(ip, user, pwd, db, port)


def shutdown_env(ip, user, pwd, db, port):
    deactivate_fci(ip, user, pwd, db, port)
    lock_brakes(ip, user, pwd, db, port)


if __name__ == "__main__":
    ip = "192.168.3.200"
    port = 27005
    user = "Abdalla@AIRoCA"
    password = "airoca@123"
    db = "miosL"
    setup_env(ip, user, password, db, port)
    # shutdown_env(ip, user, password, db, port)
