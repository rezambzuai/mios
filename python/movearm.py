from python.janinetest import TestException
from utils.ws_client import start_task, wait_for_task, call_method
import numpy as np

# Joint limits (radians)
JOINT_LIMITS = np.array([
    [-2.8973,  2.8973],   # q1
    [-1.7628,  1.7628],   # q2
    [-2.8973,  2.8973],   # q3
    [-3.0718, -0.0698],   # q4
    [-2.8973,  2.8973],   # q5
    [-0.0175,  3.7525],   # q6
    [-2.8973,  2.8973]    # q7
])


def msg_error(assertion, test, msg, rtn):
    if assertion is False:
        print("Error during test: " + test)
        print(rtn)
        raise TestException(msg)


# --- Validation ---
def validate_joint_limits(q):
    if len(q) != len(JOINT_LIMITS):
        raise ValueError(f"Expected {len(JOINT_LIMITS)} joints, got {len(q)}")
    
    within_limits = np.logical_and(q >= JOINT_LIMITS[:, 0], q <= JOINT_LIMITS[:, 1])
    
    if np.all(within_limits):
        return True
    else:
        print("Some joint values are out of range:")
        for i, valid in enumerate(within_limits, start=1):
            if not valid:
                print(f"  q{i}: {q[i-1]:.6f} not in [{JOINT_LIMITS[i-1,0]}, {JOINT_LIMITS[i-1,1]}]")
        return False


if __name__ == "__main__":
    """
    q_g is the joints value in radians, the range of them are as bellow: (https://github.com/frankarobotics/franka_ros/blob/develop/franka_description/robots/panda/joint_limits.yaml)
    q1: [-2.8973, 2.8973]
    q2: [-1.7628, 1.7628]
    q3: [-2.8973, 2.8973]
    q4: [-3.0718, -0.0698]
    q5: [-2.8973, 2.8973]
    q6: [-0.0175, 3.7525]
    q7: [-2.8973, 2.8973]
    """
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
        if not validate_joint_limits(q):
            continue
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
