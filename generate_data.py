"""
Dataset generator for TicketSense assessment.
Generates realistic customer support tickets with sentiment, urgency, product, category, and order ID.
"""
import pandas as pd
import random

random.seed(42)

tickets_data = [
    # Negative tickets
    ("My order has not arrived yet. It's been two weeks past the delivery estimate!", "negative", "high", "ORD-10021", "Smart Watch V2", "Wearables"),
    ("The screen cracked on the first day itself. Terrible build quality, I want a refund.", "negative", "critical", "ORD-10022", "Aura Display 27", "Monitors"),
    ("Your customer service phone line disconnected three times in a row. Very frustrating experience.", "negative", "high", "ORD-10023", "Support Service", "Customer Support"),
    ("The battery drains in less than 2 hours. This is not what was advertised in the specs.", "negative", "medium", "ORD-10024", "EchoPods Pro", "Audio"),
    ("I was billed twice on my credit card for the same subscription. Please reverse the duplicate charge immediately.", "negative", "critical", "ORD-10025", "CloudSync Monthly", "Software"),
    ("The mobile application crashes every time I tap on account settings after the latest update.", "negative", "high", "ORD-10026", "Mobile App iOS", "Software"),
    ("Received the wrong color and wrong model altogether. Please initiate replacement right away.", "negative", "high", "ORD-10027", "UltraBook 15", "Laptops"),
    ("The user interface is extremely confusing and slow. It takes 10 clicks just to export an invoice.", "negative", "medium", "ORD-10028", "ERP Lite", "Software"),
    ("Defective power adapter received, sparks flew when plugged in! Severe safety concern.", "negative", "critical", "ORD-10029", "PowerBrick 65W", "Accessories"),
    ("Package was delivered in torn packaging and the internal seal was broken.", "negative", "high", "ORD-10030", "Wireless Mouse", "Peripherals"),
    ("No response from your email support for 5 business days. Completely unacceptable delay.", "negative", "high", "ORD-10031", "Support Service", "Customer Support"),
    ("Audio latency is awful during gaming sessions. Mic is also very quiet.", "negative", "medium", "ORD-10032", "EchoPods Pro", "Audio"),
    ("The cooling fan is making a grinding noise right out of the box. Extremely disappointed.", "negative", "high", "ORD-10033", "UltraBook 15", "Laptops"),
    ("Cancellation request was ignored and money was deducted anyway. Fraudulent behavior.", "negative", "critical", "ORD-10034", "CloudSync Annual", "Software"),
    ("The strap broke during my morning jog. Cheap material used.", "negative", "medium", "ORD-10035", "Smart Watch V2", "Wearables"),
    ("Cannot reset password, reset link email never arrives in inbox or spam.", "negative", "high", "ORD-10036", "Identity Portal", "Software"),
    ("Bluetooth keeps disconnecting every 5 minutes from my laptop.", "negative", "medium", "ORD-10037", "Wireless Mouse", "Peripherals"),
    ("Camera resolution is very blurry and pixelated under normal room lighting.", "negative", "medium", "ORD-10038", "Webcam HD Pro", "Peripherals"),
    ("Product manual came in a foreign language with no English translation available.", "negative", "low", "ORD-10039", "Smart Watch V2", "Wearables"),
    ("Delivery person refused to bring the heavy monitor up to the second floor.", "negative", "medium", "ORD-10040", "Aura Display 27", "Monitors"),

    # Neutral tickets
    ("Could you please provide the tracking number for order ORD-10041?", "neutral", "low", "ORD-10041", "Smart Watch V2", "Wearables"),
    ("How do I update the shipping address on an order placed 10 minutes ago?", "neutral", "medium", "ORD-10042", "UltraBook 15", "Laptops"),
    ("What are the system requirements to run the software on Windows 11?", "neutral", "low", "ORD-10043", "ERP Lite", "Software"),
    ("Is the Aura Display 27 compatible with VESA 100x100 wall mounts?", "neutral", "low", "ORD-10044", "Aura Display 27", "Monitors"),
    ("I would like to request an updated invoice with my company VAT/GST number.", "neutral", "medium", "ORD-10045", "PowerBrick 65W", "Accessories"),
    ("Where can I download the latest firmware update for the EchoPods Pro?", "neutral", "low", "ORD-10046", "EchoPods Pro", "Audio"),
    ("Can I change my payment method from monthly credit card to annual PayPal?", "neutral", "low", "ORD-10047", "CloudSync Monthly", "Software"),
    ("What is the warranty period for replacement parts under the standard plan?", "neutral", "low", "ORD-10048", "UltraBook 15", "Laptops"),
    ("Do you offer student discounts or educational pricing for software licenses?", "neutral", "low", "ORD-10049", "ERP Lite", "Software"),
    ("Please confirm if the package requires a physical signature upon delivery.", "neutral", "low", "ORD-10050", "Aura Display 27", "Monitors"),
    ("How many devices can be synced simultaneously under one account?", "neutral", "low", "ORD-10051", "CloudSync Monthly", "Software"),
    ("I need to know the return policy window for unopened accessories.", "neutral", "low", "ORD-10052", "PowerBrick 65W", "Accessories"),
    ("Is there an option to extend the warranty for another 2 years?", "neutral", "low", "ORD-10053", "Smart Watch V2", "Wearables"),
    ("Can I use this webcam with third-party streaming software like OBS?", "neutral", "low", "ORD-10054", "Webcam HD Pro", "Peripherals"),
    ("Please send the user manual PDF to my registered email address.", "neutral", "low", "ORD-10055", "EchoPods Pro", "Audio"),
    ("What are the available color options for the replacement bands?", "neutral", "low", "ORD-10056", "Smart Watch V2", "Wearables"),
    ("Does the mouse support programmable macro buttons on macOS?", "neutral", "low", "ORD-10057", "Wireless Mouse", "Peripherals"),
    ("Inquiring about corporate bulk order discounts for 50 units.", "neutral", "low", "ORD-10058", "UltraBook 15", "Laptops"),
    ("Where are your authorized repair service centers located in Chicago?", "neutral", "medium", "ORD-10059", "Aura Display 27", "Monitors"),
    ("Could you clarify whether cloud backup is encrypted at rest?", "neutral", "low", "ORD-10060", "CloudSync Annual", "Software"),

    # Positive tickets
    ("Thank you so much! The replacement laptop arrived today and works flawlessly.", "positive", "low", "ORD-10061", "UltraBook 15", "Laptops"),
    ("Sarah from customer support was incredibly helpful and solved my issue in minutes. Kudos!", "positive", "low", "ORD-10062", "Support Service", "Customer Support"),
    ("The sound quality on EchoPods Pro is astonishing for the price. Best headphones I have owned.", "positive", "low", "ORD-10063", "EchoPods Pro", "Audio"),
    ("Display colors are vibrant and zero dead pixels. Fantastic gaming and editing monitor!", "positive", "low", "ORD-10064", "Aura Display 27", "Monitors"),
    ("Fastest delivery ever! Ordered yesterday afternoon and arrived this morning.", "positive", "low", "ORD-10065", "PowerBrick 65W", "Accessories"),
    ("The new UI update in version 3.0 made workflows 10x faster. Outstanding job product team!", "positive", "low", "ORD-10066", "ERP Lite", "Software"),
    ("Battery life exceeds expectations - lasting 4 full days on a single charge.", "positive", "low", "ORD-10067", "Smart Watch V2", "Wearables"),
    ("Effortless refund processing. Really appreciate the hassle-free customer policy.", "positive", "low", "ORD-10068", "Support Service", "Customer Support"),
    ("The ergonomics of this mouse completely relieved my wrist pain during work.", "positive", "low", "ORD-10069", "Wireless Mouse", "Peripherals"),
    ("Crystal clear video quality on Zoom calls. My colleagues immediately noticed the upgrade.", "positive", "low", "ORD-10070", "Webcam HD Pro", "Peripherals"),
    ("Impressed with the automated backup feature. It saved our team from losing critical files yesterday.", "positive", "low", "ORD-10071", "CloudSync Annual", "Software"),
    ("Great packaging and premium build materials. Feels like a high-end luxury gadget.", "positive", "low", "ORD-10072", "Smart Watch V2", "Wearables"),
    ("Your tech support agent walked me through the driver installation with immense patience.", "positive", "low", "ORD-10073", "Support Service", "Customer Support"),
    ("Lightweight, super-fast boot time, and quiet fans. Highly recommend this laptop.", "positive", "low", "ORD-10074", "UltraBook 15", "Laptops"),
    ("Seamless data migration from my old device. Everything worked on the first try.", "positive", "low", "ORD-10075", "Smart Watch V2", "Wearables"),
    ("Excellent value for money. Built solid and cables are heavy-duty braided.", "positive", "low", "ORD-10076", "PowerBrick 65W", "Accessories"),
    ("Outstanding noise cancellation during flights. Completely blocked out cabin noise.", "positive", "low", "ORD-10077", "EchoPods Pro", "Audio"),
    ("I love the minimalist design and smooth scrolling. Five stars!", "positive", "low", "ORD-10078", "Wireless Mouse", "Peripherals"),
    ("Quick response from live chat agent Alex who solved my billing inquiry immediately.", "positive", "low", "ORD-10079", "Support Service", "Customer Support"),
    ("Crisp text rendering and HDR looks magnificent. Best purchase this year.", "positive", "low", "ORD-10080", "Aura Display 27", "Monitors")
]

# Expand dataset to 180 rows with slight variations to ensure robust training
all_rows = []
ticket_id_counter = 1000

for cycle in range(3):
    for text, sentiment, urgency, order_id, product, category in tickets_data:
        ticket_id_counter += 1
        # Add slight realistic prefix/suffix variation if cycle > 0
        if cycle == 1:
            variation_text = f"Hello support, {text.lower()}"
        elif cycle == 2:
            variation_text = f"Regarding my recent order: {text}"
        else:
            variation_text = text
            
        all_rows.append({
            "ticket_id": f"TCK-{ticket_id_counter}",
            "ticket_text": variation_text,
            "sentiment": sentiment,
            "urgency": urgency,
            "order_id": f"ORD-{random.randint(10000, 99999)}",
            "product_name": product,
            "category": category
        })

df = pd.DataFrame(all_rows)
df.to_csv("data/ticketsense_dataset.csv", index=False)
print(f"Generated {len(df)} tickets in data/ticketsense_dataset.csv")
print("Class distribution:\n", df['sentiment'].value_counts())
