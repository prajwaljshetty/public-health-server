MAX_READ_NOTIFICATIONS = 50
MAX_UNREAD_NOTIFICATIONS = 50
SUPPORTED_NOTIFICATION_LANGUAGES = ('en' , 'kn')


HOUSE_NOTIFICATIONS = {
    "pickup_request_received": {
        "type": "request",
        "en": {
            "title": "Request Received",
            "description": "We've received your pickup request. We'll keep you updated!"
        },
        "kn": {
            "title": "ವಿನಂತಿ ಸ್ವೀಕರಿಸಲಾಗಿದೆ",
            "description": "ನಿಮ್ಮ ಸಂಗ್ರಹಣೆ ವಿನಂತಿ ನಮಗೆ ತಲುಪಿದೆ. ಮುಂದಿನ ಮಾಹಿತಿಯನ್ನು ನಿಮಗೆ ತಿಳಿಸುತ್ತೇವೆ!"
        }
    },

    "pickup_initiated": {
        "type": "pickup",
        "en": {
            "title": "Your Pickup Is in the Queue",
            "description": "Your request has been shared with our workers. Someone will pick it up soon!"
        },
        "kn": {
            "title": "ನಿಮ್ಮ ಸಂಗ್ರಹಣೆ ಸರದಿಯಲ್ಲಿದೆ",
            "description": "ನಿಮ್ಮ ವಿನಂತಿಯನ್ನು ನಮ್ಮ ಕೆಲಸಗಾರರಿಗೆ ಕಳುಹಿಸಲಾಗಿದೆ. ಶೀಘ್ರದಲ್ಲೇ ಯಾರಾದರೂ ಅದನ್ನು ಸ್ವೀಕರಿಸುತ್ತಾರೆ!"
        }
    },

    "pickup_accepted": {
        "type": "pickup",
        "en": {
            "title": "A Worker Is on It!",
            "description": "Your pickup request has been accepted. Your collection is one step closer!"
        },
        "kn": {
            "title": "ಕೆಲಸಗಾರರು ವಿನಂತಿಯನ್ನು ಸ್ವೀಕರಿಸಿದ್ದಾರೆ!",
            "description": "ನಿಮ್ಮ ಸಂಗ್ರಹಣೆ ವಿನಂತಿಯನ್ನು ಸ್ವೀಕರಿಸಲಾಗಿದೆ. ನಿಮ್ಮ ತ್ಯಾಜ್ಯ ಸಂಗ್ರಹಣೆ ಇನ್ನೊಂದು ಹೆಜ್ಜೆ ಹತ್ತಿರವಾಗಿದೆ!"
        }
    },

    "pickup_completed": {
        "type": "pickup",
        "en": {
            "title": "Pickup Complete!",
            "description": "Your waste has been collected successfully. Thanks for keeping your community clean!"
        },
        "kn": {
            "title": "ಸಂಗ್ರಹಣೆ ಪೂರ್ಣಗೊಂಡಿದೆ!",
            "description": "ನಿಮ್ಮ ತ್ಯಾಜ್ಯವನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಸಂಗ್ರಹಿಸಲಾಗಿದೆ. ನಿಮ್ಮ ಪರಿಸರವನ್ನು ಸ್ವಚ್ಛವಾಗಿಡಲು ಸಹಕರಿಸಿದ್ದಕ್ಕಾಗಿ ಧನ್ಯವಾದಗಳು!"
        }
    },

    "reward_earned": {
        "type": "reward",
        "en": {
            "title": "You've Earned {points} Points!",
            "description": "Nice work! Your contribution just earned you {points} reward points."
        },
        "kn": {
            "title": "{points} ಅಂಕಗಳನ್ನು ಗಳಿಸಿದ್ದೀರಿ!",
            "description": "ಅದ್ಭುತ! ನಿಮ್ಮ ಕೊಡುಗೆಗಾಗಿ ನಿಮಗೆ {points} ಬಹುಮಾನ ಅಂಕಗಳು ದೊರೆತಿವೆ."
        }
    }
}

WORKER_NOTIFICATIONS = {
    "pickup_assigned": {
        "type": "pickup",
        "en": {
            "title": "A New Pickup for You!",
            "description": "You've got a new waste collection request. Take a look and accept it when you're ready!"
        },
        "kn": {
            "title": "ನಿಮಗಾಗಿ ಹೊಸ ಸಂಗ್ರಹಣೆ!",
            "description": "ನಿಮಗೆ ಹೊಸ ತ್ಯಾಜ್ಯ ಸಂಗ್ರಹಣೆ ವಿನಂತಿ ಬಂದಿದೆ. ಪರಿಶೀಲಿಸಿ, ಸಿದ್ಧರಾದಾಗ ಸ್ವೀಕರಿಸಿ!"
        }
    },

    "collection_completed": {
        "type": "pickup",
        "en": {
            "title": "Great Work! Pickup Complete",
            "description": "You've successfully completed the collection. Thanks for helping keep the community clean!"
        },
        "kn": {
            "title": "ಅದ್ಭುತ ಕೆಲಸ! ಸಂಗ್ರಹಣೆ ಪೂರ್ಣಗೊಂಡಿದೆ",
            "description": "ನೀವು ಸಂಗ್ರಹಣೆಯನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಪೂರ್ಣಗೊಳಿಸಿದ್ದೀರಿ. ನಮ್ಮ ಪರಿಸರವನ್ನು ಸ್ವಚ್ಛವಾಗಿಡಲು ಸಹಕರಿಸಿದ್ದಕ್ಕಾಗಿ ಧನ್ಯವಾದಗಳು!"
        }
    }
}