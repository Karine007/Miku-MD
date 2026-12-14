# Friend Zone (website prototype)

An event booking site: anyone can create an event (movie night, football match, birthday, restaurant deal…), set a price per person and a number of places, and people pay to reserve. Each guest gets a ticket with a QR code that the organizer checks at the door.

## Run it

It is a static site, no build step:

```bash
cd friendzone
python3 -m http.server 8000
# open http://localhost:8000
```

## What's in this prototype

- **Events**: browse, search, filter by category and city; upcoming and past events.
- **Event page**: details, places left, who's going, photos from past editions, share link.
- **Booking**: name, phone, number of places, Mobile Money (MTN / Orange) or card. Payment is **simulated**.
- **Tickets**: unique code + QR code, saved under "My tickets".
- **Create event**: price (0 = free), place limit, optional discount %, cover picture and past photos.
- **Organizer**: money collected, places sold, guest list per event, door check-in by ticket code (a ticket works once).

Data is stored in the browser (`localStorage`) only. A real version needs a backend (accounts, database, real payment provider, QR scanning).

`qrcode.js` is [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator) 1.4.4 (MIT).
