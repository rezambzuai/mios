from python.janinetest import TestException
from utils.ws_client import start_task, wait_for_task, call_method
import numpy as np


def msg_error(assertion, test, msg, rtn):
    if assertion is False:
        print("Error during test: " + test)
        print(rtn)
        raise TestException(msg)


if __name__ == "__main__":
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
        response = call_method(robot, 12000, "set_object", payload={"object": "GoalPose", "q": q.tolist()})
        response = call_method(robot, 12000, "get_state")
        print("positon before move" + str(response["result"]["q"]))
        response = start_task(
            robot, "MoveToJointPose", parameters={"parameters": {"q_g": q.tolist(), "pose": "GoalPose"}}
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
