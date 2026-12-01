from typing_extensions import TypedDict

class State(TypedDict):
    message: str

def helloNode(state: State):
    return {
        "message": f"Hello, {state['message']}"
    }

def firstNode(state: State):
    return {
        "message": state['message'] + ", First message"
    }

def secondNode(state: State):
    return { 
        "message": state['message'] + ", Second message"
    }

if __name__ == "__main__":
    state = State({"message": "First State Created"})
    print("State", state)

    node = firstNode({"message": "Ramya"})
    print("Node", node)
