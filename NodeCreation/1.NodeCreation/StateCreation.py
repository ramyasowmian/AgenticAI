from typing_extensions import TypedDict


# -----------------------------------------------------------------------------
# 1. LangGraph State Definition
# -----------------------------------------------------------------------------
class State(TypedDict):
    """Shared state passed between nodes in the graph."""
    message: str


# -----------------------------------------------------------------------------
# 2. Graph Nodes
# -----------------------------------------------------------------------------
def helloNode(state: State):
    """Prefix the incoming message with a greeting."""
    return {
        "message": f"Hello, {state['message']}"
    }


def firstNode(state: State):
    """Append the first step suffix to the state message."""
    return {
        "message": state['message'] + ", First message"
    }


def secondNode(state: State):
    """Append the second step suffix to the state message."""
    return {
        "message": state['message'] + ", Second message"
    }


# -----------------------------------------------------------------------------
# 3. Direct Node & State Test
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    state = State({"message": "First State Created"})
    print("State", state)

    node = firstNode({"message": "Ramya"})
    print("Node", node)
