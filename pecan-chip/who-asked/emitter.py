"""Toy inference path. The only permitted action is a single amber blink."""
import json


def forward(model_bytes, features):
    # Integer network with two ReLU units and a threshold output.
    weights = json.loads(model_bytes)
    x,y = features
    if type(x) is not int or type(y) is not int or not (0<=x<=1 and 0<=y<=1):
        raise ValueError("two synthetic input bits required")
    hidden = [max(0, a*x + b*y + bias) for a,b,bias in weights["hidden"]]
    u,v,bias = weights["readout"]
    return u*hidden[0] + v*hidden[1] + bias > 0


def emit(model_bytes, features, policy, measurement_id, ticket_id):
    if not forward(model_bytes, features):
        return None
    return dict(kind="pecan.ask/1", measurement=measurement_id, ticket=ticket_id,
                action=json.loads(policy), decision="request")
