import os
import sys
import ssl
import urllib.request
import asyncio
from uuid import uuid4
from datetime import datetime, UTC, date, time
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

# Models and definitions
from app.db.models import Listing, Slot, Host
from app.media.store import Media
from app.booking.slots import generate_slots

EXPERIENCES = [
    {
        "id": "1",
        "title_en": "Jaipur Hand Block Printing Workshop",
        "description_hi": "नमस्ते! मैं जयपुर से हूँ। हमारे यहाँ traditional wooden blocks से कपड़े पर printing सिखायी जाती है। आप अपना design बनाएंगे और एक beautiful printed stole घर ले जा सकते हैं।",
        "description_en": "Learn the timeless art of Jaipur hand block printing with authentic wooden blocks carved by local artisans. You will create your own design on fabric and take home a beautiful hand-printed stole.",
        "category": "craft",
        "price_per_person_paise": 79900,
        "duration_min": 120,
        "max_guests": 6,
        "weekdays": [0, 1, 2, 3, 4, 5, 6],
        "start_time": time(11, 0),
        "img_url": "https://images.openai.com/static-rsc-4/VLffm9O_cOJ-GGJ6VZ-hEZwXuHe0Gv9fm7ko1LjShGlQYDBd9GjgZNae-2E89eDlX9fcYoFTScVmGwxTEMxgQVlg6EFGjCI3AP9gT8Iwsq-9bEU62WC7Rn2qpQHldad2dkbhXmO7wWQVvv4gxYckGho8AQDBE1CfR34Th7RAQZs?purpose=inline",
        "city": "जयपुर",
        "area": "Sanganer",
        "landmark_hi": "सांगानेर बस स्टैंड के पास",
        "landmark_en": "Near Sanganer Bus Stand"
    },
    {
        "id": "2",
        "title_en": "Jaipur Blue Pottery Painting",
        "description_hi": "आइये और जयपुर की famous blue pottery के बारे में जानिए। मैं आपको pottery पर traditional patterns paint करना सिखाऊंगा। आप अपना handmade ceramic piece साथ ले जा सकते हैं।",
        "description_en": "Discover the heritage of Jaipur's famous blue pottery. In this hands-on workshop, you will paint traditional floral and geometric motifs onto glazed ceramics and take home your handmade piece.",
        "category": "craft",
        "price_per_person_paise": 59900,
        "duration_min": 90,
        "max_guests": 6,
        "weekdays": [0, 1, 2, 3, 4, 5, 6],
        "start_time": time(14, 0),
        "img_url": "https://images.openai.com/static-rsc-4/O_5VEqZHWt2DYcvOwx6PW8HSAcUb7q73fdfJXObL3E-c_ofO44AKN4m5cszW769IcK9yEBFsv6V90HpB-IWQju6HZbcg-Q2k_qYxBkD4nA1N_SlcTcEPk0OhXhWZPQ6eWv8L_SQNATABNlQg6vaOdYo-EufPvTmCeHFA3_1D-bS0l2xL6sUgzfCFOXy0oY_W?purpose=inline",
        "city": "जयपुर",
        "area": "Civil Lines",
        "landmark_hi": "हवा महल के नज़दीक",
        "landmark_en": "Near Hawa Mahal market"
    },
    {
        "id": "3",
        "title_en": "Traditional Pottery Making",
        "description_hi": "नमस्ते जी! मिट्टी के साथ काम करने का experience बहुत relaxing होता है। मैं आपको pottery wheel पर दिया, cup और छोटे decorative items बनाना सिखाऊंगी।",
        "description_en": "Work on an authentic spinning potter's wheel with natural clay. Feel the calm and therapeutic joy of shaping clay into diyas, cups, and bowls guided by an experienced home potter.",
        "category": "craft",
        "price_per_person_paise": 69900,
        "duration_min": 120,
        "max_guests": 4,
        "weekdays": [0, 1, 2, 3, 4, 5, 6],
        "start_time": time(10, 0),
        "img_url": "https://images.openai.com/static-rsc-4/ZHngKDrdfL4bwOo8BkeRAX2p7FLeiKZcli0CyltzGuBXWu0VKWR-xql0NxfXvnOI6JUpDpzcZven9SvHY2ZGVZRh7CEt_VGTB--8obLN8Elr_-2uloJT-bT5_8U5I53dlERv_UpfEZEUayt0XCJ66wyg1RUbD3uTAXjnYHu05Y4Ni9d0AXKf3gF-JmtsuMdJ?purpose=inline",
        "city": "जयपुर",
        "area": "Amer Road",
        "landmark_hi": "आमेर फोर्ट के पास",
        "landmark_en": "Near Amer Fort"
    },
    {
        "id": "4",
        "title_en": "Traditional Handloom Weaving",
        "description_hi": "हमारे परिवार में कई generations से weaving का काम होता आ रहा है। आप traditional loom देखेंगे और खुद भी weaving try कर सकते हैं।",
        "description_en": "Step inside a multigenerational weaving family home. Watch the rhythm of the wooden handloom, understand natural yarn preparation, and try your own hand at weaving a traditional motif.",
        "category": "craft",
        "price_per_person_paise": 89900,
        "duration_min": 120,
        "max_guests": 5,
        "weekdays": [0, 1, 2, 3, 4, 5, 6],
        "start_time": time(15, 30),
        "img_url": "https://images.openai.com/static-rsc-4/JhMlsNIHzKcbCowfqikq6jdiBflYNfu2UkIe0yqOJwrSmTwp9Om9-VECNsk5CBFn_ToR7quyluv-kELNSwy6p3zdLqI9trw85s5xJle8OqVMEtF85sQ6ti76MS6reVQbyqYK2geJ6cV_c73vw3QmSxtjB0AZtkLeMWgA8qmDs4w?purpose=inline",
        "city": "जयपुर",
        "area": "Old City",
        "landmark_hi": "त्रिपोलिया बाज़ार",
        "landmark_en": "Near Tripolia Bazaar"
    },
    {
        "id": "5",
        "title_en": "Rajasthani Home Kitchen Experience",
        "description_hi": "पधारो सा! आप मेरे घर आकर traditional dal baati churma बनाना सीख सकते हैं। हम साथ में cooking करेंगे और end में घर के बने खाने का मज़ा लेंगे।",
        "description_en": "Welcome into an authentic Rajasthani family kitchen! Learn how to make Dal Baati Churma from scratch, cook over ghee and open flames, and sit down together for a hearty home-cooked meal.",
        "category": "food",
        "price_per_person_paise": 99900,
        "duration_min": 180,
        "max_guests": 6,
        "weekdays": [0, 1, 2, 3, 4, 5, 6],
        "start_time": time(12, 0),
        "food_type": "veg",
        "img_url": "https://images.openai.com/static-rsc-4/CvpRdK5VNes3vdMhG_uvab7gO7A2p3yMkKDoEEvtJDtHhusT6ljZSKsQX1Jecx5_0RrPJkG3eayh2fbnta8LB1_7ESrY7gjfjZ4C_-oDun3SrKCqZlbeXc5ZulB51g0Zr01_UjUoml---EvGvghCkOGIr9uxuoqJ33i8hwhUSso?purpose=inline",
        "city": "जयपुर",
        "area": "Bani Park",
        "landmark_hi": "बानी पार्क कबीर मार्ग",
        "landmark_en": "Kabir Marg, Bani Park"
    },
    {
        "id": "6",
        "title_en": "Indian Chai & Snacks Session",
        "description_hi": "चाय तो सब बनाते हैं, लेकिन perfect मसाला चाय का अपना secret होता है! मैं आपको अपनी special chai recipe और homemade पकोड़े बनाना सिखाऊंगी।",
        "description_en": "Chai is an emotion in India. Learn the secrets of brewing aromatic Kadak Masala Chai with freshly crushed spices, paired with crispy hot homemade monsoon pakodas and spicy green chutney.",
        "category": "food",
        "price_per_person_paise": 39900,
        "duration_min": 60,
        "max_guests": 8,
        "weekdays": [0, 1, 2, 3, 4, 5, 6],
        "start_time": time(16, 30),
        "food_type": "veg",
        "img_url": "https://images.openai.com/static-rsc-4/i67waVmSTCVh79-nSsNbzLx6iL4roV2tjqe3aPH1W6rYgu0G88oeAZs2NV9kWxdTcO3P5uxyD-VjJ3waGma-6j_Zr18sBJ2TIJiN5Mkrs2kAgu6j8qAkwVkkbYDsKHZqlq0em0JNbmwfxkFO18IRxi5JuQoeZPdEW1gjYJslxsk?purpose=inline",
        "city": "जयपुर",
        "area": "C-Scheme",
        "landmark_hi": "अशोक मार्ग सी-स्कीम",
        "landmark_en": "Near Ashok Marg, C-Scheme"
    },
    {
        "id": "7",
        "title_en": "Homemade Samosa & Kachori Workshop",
        "description_hi": "आइये, मेरे साथ crispy समोसे और authentic कचौरी बनाना सीखिये। मैं आपको dough prepare करना, stuffing बनाना और perfect frying के tips दूंगी।",
        "description_en": "Master the art of flaky, crispy Indian snacks. Learn the perfect dough kneading technique, spicy potato and dal fillings, intricate folding shapes, and the secrets of deep frying to golden perfection.",
        "category": "food",
        "price_per_person_paise": 59900,
        "duration_min": 120,
        "max_guests": 6,
        "weekdays": [0, 1, 2, 3, 4, 5, 6],
        "start_time": time(15, 0),
        "food_type": "veg",
        "img_url": "https://images.openai.com/static-rsc-4/qkO6Un8zi1jgK3zbTDeMLVL6rpZRM1WFJNgOMuG03IwI7UhRP6rRmnRosp-7eX48npIdKzJGsOEaUkisc2GurwRjhoHyxF1dV1uBYZ27Yux-rCSJjwH-f5HAlgj_-IIJAaxH5abTCOoy0QMYHO0XNaHBHQh3fjVMTTB8nlAVKSo?purpose=inline",
        "city": "जयपुर",
        "area": "Malviya Nagar",
        "landmark_hi": "गौरव टॉवर के पीछे",
        "landmark_en": "Behind Gaurav Tower"
    },
    {
        "id": "8",
        "title_en": "Indian Traditional Sweets Making",
        "description_hi": "हमारे घर में festivals पर traditional मिठाई बनायी जाती है। आप मेरे साथ बेसन के लड्डू और पेड़ा बनाना सीखेंगे और fresh sweets taste भी करेंगे।",
        "description_en": "Celebrate the sweetness of Indian festivals. In this sweet-making masterclass, you will roast aromatic besan in pure desi ghee, craft melt-in-mouth laddoos, shape soft mawa pedas, and sample festive treats.",
        "category": "food",
        "price_per_person_paise": 69900,
        "duration_min": 120,
        "max_guests": 6,
        "weekdays": [0, 1, 2, 3, 4, 5, 6],
        "start_time": time(11, 0),
        "food_type": "veg",
        "img_url": "https://images.openai.com/static-rsc-4/dT4W5eQ-ZASrV-x18Z7B_bhYdduEuvVYSTx-r4W7N__Figy6VOnUYnRitRxtVnWQBtsIM_x3KI-CeaEpYy3hzQJq6EVv-_tqBGBHF-zwkEAHhMa89ACdFCub6YneDpYdZOAgutLH7qeXSj3OiAIZ9uOj3irJ9Lyab0midQ8FnHg?purpose=inline",
        "city": "जयपुर",
        "area": "Raja Park",
        "landmark_hi": "राजा पार्क पंचवटी सर्कल",
        "landmark_en": "Near Panchwati Circle, Raja Park"
    },
    {
        "id": "9",
        "title_en": "Rajasthani Folk Music Evening",
        "description_hi": "मैं एक local folk musician हूँ। आपको traditional Rajasthani लोक गीत और instruments के बारे में बताऊंगा। शाम को live music के साथ cultural experience enjoy कीजिये।",
        "description_en": "Spend an enchanting evening of soul-stirring Rajasthani folk music. Listen to desert melodies played on rare traditional instruments like the Ravanahatha and Khartal, with stories and songs of royal Rajasthan.",
        "category": "music",
        "price_per_person_paise": 79900,
        "duration_min": 90,
        "max_guests": 8,
        "weekdays": [0, 1, 2, 3, 4, 5, 6],
        "start_time": time(18, 0),
        "img_url": "https://images.openai.com/static-rsc-4/9kDjhYmEQoZ1ZgxTVbbGLGePiTJq7EXlB3u--38O0gnbizWW9g6tRDmJGGV5ThLQ113etcwWwDWLgcUAz9Dn9mGZ6yqwQ7n4kfE03L_YvfTnsjFaoXB-a1M87kgjKBuXpeI1cE5RwPDlwJWp1V2XLK9DXwExebHf_oWr61Iwqd8?purpose=inline",
        "city": "जयपुर",
        "area": "Jawahar Nagar",
        "landmark_hi": "जवाहर कला केंद्र के पास",
        "landmark_en": "Near Jawahar Kala Kendra"
    },
    {
        "id": "10",
        "title_en": "Village Farm Life Experience",
        "description_hi": "नमस्ते! आप हमारे farm पर आकर खेती का असली experience ले सकते हैं। मैं आपको crops, irrigation और organic farming के बारे में बताऊंगा। Fresh farm produce भी taste कर सकते हैं।",
        "description_en": "Escape the city buzz and spend time on an authentic rustic farm. Walk through seasonal crops, learn age-old organic farming and water-harvesting practices, and enjoy freshly plucked farm greens with buttermilk.",
        "category": "culture",
        "price_per_person_paise": 49900,
        "duration_min": 120,
        "max_guests": 8,
        "weekdays": [0, 1, 2, 3, 4, 5, 6],
        "start_time": time(9, 30),
        "img_url": "https://images.openai.com/static-rsc-4/xPU0knrXOSLVHVpiJnisZI5ZtFsY_tiPESGyrv47ivzI6nS7FpAWheI9O13YOnCPl7oUwzGDNihdkjSumAcqbZONMNVvR-HnFlGzau43x2LHs1wxoCLlVS-A-UfIYY6XaM0cuM45Ww7ANGFVGWt25o5-ajeTtOhgRXRQxegHyRc?purpose=inline",
        "city": "जयपुर",
        "area": "Kukas Outskirts",
        "landmark_hi": "कूकस रीको मोड़",
        "landmark_en": "Kukas RIICO Turn"
    },
    {
        "id": "11",
        "title_en": "Traditional Mehndi Art Session",
        "description_hi": "मैं आपको traditional Indian mehndi designs बनाना सिखाऊंगी। Beginners भी join कर सकते हैं। हम basic patterns से start करके beautiful designs create करेंगे।",
        "description_en": "Immerse yourself in the fragrant tradition of henna art. Learn how to prepare silky henna paste, hold the cone, draw delicate mandalas and peacocks, and have beautiful organic mehndi applied on your hands.",
        "category": "culture",
        "price_per_person_paise": 49900,
        "duration_min": 90,
        "max_guests": 6,
        "weekdays": [0, 1, 2, 3, 4, 5, 6],
        "start_time": time(14, 0),
        "img_url": "https://images.openai.com/static-rsc-4/lxIOxWNkOPN2mEkIUDNE9aZxAHUrckGeeIYOHCoJqWvBUuXH-zn6Rphs_fDnvndHyFhYyJVbsgyub-v27-59KOxLSJhCXYikvj8521TO_reQiTygErxq7WukoTeASbC0qIYkUCstzXNUn8SCxaTeIDVel2tjiCvEOSqugBJqnno?purpose=inline",
        "city": "जयपुर",
        "area": "Mansarovar",
        "landmark_hi": "मानसरोवर मेट्रो स्टेशन",
        "landmark_en": "Near Mansarovar Metro"
    },
    {
        "id": "12",
        "title_en": "Traditional Rangoli Art Workshop",
        "description_hi": "आप मेरे साथ traditional rangoli बनाना सीखिये। मैं आपको colors, patterns और festival designs के different techniques सिखाऊंगी।",
        "description_en": "Discover the vibrant courtyard art of Rangoli. Using colored quartz powders, flower petals, and stencils, learn how Indian households welcome guests and prosperity with geometric and floral ground art.",
        "category": "culture",
        "price_per_person_paise": 34900,
        "duration_min": 60,
        "max_guests": 6,
        "weekdays": [0, 1, 2, 3, 4, 5, 6],
        "start_time": time(10, 30),
        "img_url": "https://images.openai.com/static-rsc-4/xSr0l1BJWJ3sPbmGgbxeY-8QWv7EY5zuObp53TQLbFGPFXm82fO3Gs4Rpy4HRTOFn682Os9iDsLEknhdDEzaG_HYTgeU_G26jJMMBUFkPyIsIFH9Gb4bBbcgq1ELnsK7DuqCbHFWGN61PjDXHPX2eUhyQzkmQroy6kJ258q3EA4?purpose=inline",
        "city": "जयपुर",
        "area": "Bapu Nagar",
        "landmark_hi": "बापू नगर यूनिवर्सिटी मार्ग",
        "landmark_en": "Near Rajasthan University, Bapu Nagar"
    }
]

def download_image(url: str) -> tuple[str, bytes]:
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    with urllib.request.urlopen(req, context=ctx) as resp:
        content_type = resp.headers.get("content-type", "image/jpeg").split(";")[0]
        data = resp.read()
        return content_type, data

async def seed():
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL not set")
        sys.exit(1)
        
    engine = create_async_engine(db_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    
    async with session_factory() as session:
        # Fetch the host from the existing listing
        existing_host = await session.scalar(select(Host).limit(1))
        if not existing_host:
            print("No host found!")
            return
            
        print(f"Using Host ID: {existing_host.id} (Telegram ID: {existing_host.telegram_user_id})")
        today = date.today()
        
        for exp in EXPERIENCES:
            # Check if listing already exists
            stmt = select(Listing).where(Listing.title_en == exp["title_en"])
            existing = await session.scalar(stmt)
            if existing:
                print(f"Listing '{exp['title_en']}' already exists, skipping...")
                continue
                
            print(f"Downloading image for: {exp['title_en']}...")
            try:
                content_type, data = download_image(exp["img_url"])
            except Exception as e:
                print(f"Failed to download image for {exp['title_en']}: {e}")
                content_type = "image/jpeg"
                data = b""
                
            listing_id = uuid4()
            media_id = uuid4()
            
            listing = Listing(
                id=listing_id,
                host_id=existing_host.id,
                status="LIVE",
                category=exp["category"],
                title_en=exp["title_en"],
                description_en=exp["description_en"],
                description_hi=exp["description_hi"],
                source_transcript="Seeded directly for Mehmaan",
                price_per_person_paise=exp["price_per_person_paise"],
                city=exp["city"],
                area=exp["area"],
                location_lat=26.9124,
                location_lng=75.7873,
                landmark_hi=exp["landmark_hi"],
                landmark_en=exp["landmark_en"],
                duration_min=exp["duration_min"],
                max_guests=exp["max_guests"],
                available_weekdays=exp["weekdays"],
                start_time_local=exp["start_time"],
                food_type=exp.get("food_type"),
                published_at=datetime.now(UTC),
                created_at=datetime.now(UTC)
            )
            session.add(listing)
            
            if data:
                media = Media(
                    id=media_id,
                    kind="photo",
                    content_type=content_type,
                    data=data,
                    size_bytes=len(data),
                    listing_id=listing_id,
                    created_at=datetime.now(UTC)
                )
                session.add(media)
                
            # Generate slots for next 30 days
            slots = generate_slots(
                listing_id=listing_id,
                weekdays=exp["weekdays"],
                start_time_local=exp["start_time"],
                max_guests=exp["max_guests"],
                today=today
            )
            for s in slots:
                session.add(s)
                
            await session.commit()
            print(f"Created: {exp['title_en']} with {len(slots)} slots and media {media_id}")

    await engine.dispose()
    print("Done seeding all experiences!")

if __name__ == "__main__":
    asyncio.run(seed())
