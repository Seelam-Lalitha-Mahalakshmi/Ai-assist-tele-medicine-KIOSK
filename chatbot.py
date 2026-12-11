def get_response(message):

    message = message.lower()

    if "fever" in message:
        return "You may have a fever. Drink plenty of fluids, take rest, and consult a doctor if your temperature is above 102°F."

    elif "oxygen" in message:
        return "A normal oxygen saturation is 95% or above. If it is below 90%, seek immediate medical attention."

    elif "bp" in message or "blood pressure" in message:
        return "Maintain a healthy diet, reduce salt intake, exercise regularly, and monitor your blood pressure."

    elif "heart" in message:
        return "Chest pain or irregular heartbeat should never be ignored. Please consult a doctor immediately."

    elif "headache" in message:
        return "Stay hydrated, get enough sleep, and consult a doctor if your headache is severe or persistent."

    elif "diabetes" in message:
        return "Monitor your blood sugar regularly, follow a healthy diet, and take medications as prescribed."

    elif "covid" in message:
        return "Wear a mask if necessary, isolate yourself if symptomatic, and consult a healthcare provider."

    elif "cold" in message:
        return "Take adequate rest, stay hydrated, and monitor your symptoms."

    elif "hello" in message or "hi" in message:
        return "Hello! I am your AI Health Assistant. How can I help you today?"

    else:
        return "Please consult a healthcare professional for an accurate diagnosis. I can provide only general health guidance."