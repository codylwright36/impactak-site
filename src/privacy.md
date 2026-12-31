---
layout: default
title: ImpacTAK Privacy Policy
permalink: /privacy/
---

# ImpacTAK Privacy Policy

Last updated: December 30, 2026

ImpacTAK is made by Vaquero Technologies ("we"). This policy explains what the app does with your information.

## The short version
- ImpacTAK has no user accounts or ads, and we do not sell your data. Purchases are handled by Apple; we never see your payment details. The optional Google Maps feature uses a Google software development kit (SDK) that collects data for analytics and to provide map features.
- Your team hosts its own relay. You can send team content through that relay, a mesh radio or a direct connection. Online services also receive requests for features such as maps, weather and elevation.
- Team messages, voice and positions are end-to-end encrypted when sent to an encrypted team.

## Information the app uses

**Location.** Used to show you on the map, for navigation, ballistics and track history. Your team can receive your position when you share it on the map, send an SOS, or use missed check-ins. Online map, weather and elevation requests can also include your location or a point you select. Your track history is saved only on your device for the number of days you choose, and you can turn it off in Settings.

**Microphone.** Used for push-to-talk and voice messages that you choose to send.

**Camera.** Used to take waypoint photos and scan team invitation codes.

**Health data (heart rate, HRV, activity, oxygen saturation, body temperature).** Read only if you allow it, and shared only when you start a time-limited share with an encrypted team. Health data is never used for advertising and is not stored by us.

**Bluetooth.** Used to connect radios, PTT buttons, heart-rate monitors and weather meters that you choose.

**Garmin watches.** If you set up the ImpacTAK Vitals watch app, the watch sends heart rate, SpO₂, stress, Body Battery, respiration and steps to ImpacTAK through Garmin Connect on your iPhone, using Garmin's Connect IQ software. Readings stay on your iPhone unless you share vitals with an encrypted team. An SOS from the watch is sent to your team like any other team SOS. Garmin's privacy policy applies to Garmin Connect.

**Plate reader drive alerts.** If you turn on drive alerts, the app uses your location, including in the background while alerts are on, to warn you about mapped cameras ahead. Your position is checked on your iPhone against layers you downloaded and is not sent anywhere. Drive stats are kept only on your iPhone.

**Messages, photos and files you send.** Sent to the recipients you choose. When you use an encrypted team, the content is encrypted on your device and can be read only by your team members (and any gateways your team owner approves, which the app shows you).

## Services the app contacts
To download maps, terrain, repeater and tower data, weather and firmware, the app connects to public data services (for example Apple Maps, USGS, LANDFIRE tree-canopy data, OpenStreetMap, the FCC, Open-Meteo, Amazon-hosted terrain tiles and GitHub). Each service receives the information needed to answer a request, such as a map area, along with network information such as your IP address. Each service’s privacy policy applies. Regional mesh feeds you choose to view are read-only.

**Google Maps.** Google Maps is one of the map options in ImpacTAK on iOS. Google’s disclosure for the SDK describes the following collection:

| What Google collects | How Google uses it | Linked to you |
|---|---|---|
| Device ID | To provide map features and for analytics | Yes |
| Other Data Types (Google’s label in its disclosure) | Analytics | Yes |
| Crash Data | Analytics | No |
| Performance Data | Analytics | No |
| Product Interaction (how people use the map feature) | Analytics | No |

Google declares that it does not use any of these five categories for tracking. Its SDK disclosure does not specify what falls under “Other Data Types” or how long it keeps each category. [Google Maps SDK privacy manifest](https://github.com/googlemaps/ios-maps-sdk/blob/11.3.0/Maps/Resources/GoogleMapsResources/GoogleMaps.bundle/PrivacyInfo.xcprivacy)

**Open-Meteo.** When the app requests a forecast from Open-Meteo’s free API, it rounds latitude and longitude to two decimal places. When it requests elevation, it rounds them to four. Open-Meteo says it may collect IP addresses for maintenance and abuse prevention. Its troubleshooting logs may contain the requested coordinates. Open-Meteo says it deletes these logs after 90 days. [Open-Meteo’s privacy policy, under “Free Non-Commercial API Service”](https://open-meteo.com/en/terms)

**Weather radar and forecasts.** Radar images come from the Iowa Environmental Mesonet (Iowa State University), which receives the map area on screen. Forecasts and weather alerts come from the U.S. National Weather Service (api.weather.gov), which receives the map center rounded to four decimal places (about 11 m).

**Live aircraft.** When Aircraft is on, the app requests nearby ADS-B traffic for the map center rounded to one decimal place (about 11 km) from the feed you choose: adsb.lol by default, or a receiver or internet feed you enter in Settings. The app only reads public aircraft broadcasts; it does not send your position to other aircraft or users.

**Live cameras.** Camera images and video are loaded directly from the public agencies and sites that publish them, such as state departments of transportation, the National Park Service and USGS. Some cameras are YouTube streams, played through YouTube's embedded player, and Google's privacy policy applies to them. Each source receives a request for the camera you open, along with your IP address.

**Notifications.** If you allow notifications, your team relay keeps this device's Apple push token. When a teammate posts, the relay asks the ImpacTAK push service (run by us on Cloudflare) to show an alert such as "New message from ALPHA2" with the team name. The push service and Apple receive the push token, the team name and that short label, but never message text, voice or locations. The push service does not store tokens or alerts.

**Map layers.** Emergency services, water, fuel, repeater and plate reader layers are downloaded a state at a time from the ImpacTAK content server (run by us). The server receives which state file you download, along with your IP address. It does not receive your location.

**Repeater directories.** When you show repeaters on the map, the app asks myGMRS.com for the listings in that part of the map, in squares about 70 miles across. The Repeater Nation, RepeaterBook and Feedline Labs options are off until you choose them. A key you enter is kept in your device's Keychain and sent only to the service it belongs to. RepeaterBook's website opens inside the app, and ImpacTAK doesn't read what you type there.

**Repeaters you add or report.** If you add a repeater or report a problem with one, the app sends us what you entered: the repeater's call sign, frequency, tone, location, name and notes, and your email address if you choose to give it. We use this only to check the listing and to ask you about it. If we approve a repeater you added, everyone with the Repeater Directory can see it, but never your email address. Email us to have a submission removed.

**Signal map.** If you turn on recording, the app saves where your phone was when your mesh radio heard a signal. The points stay on your device for up to 30 days unless you export or clear them. It uses your location with the screen locked while a mesh radio is connected. It is off until you turn it on.

**Blocking and reporting people.** The list of people you block stays on your device, and nobody is told. A report opens an email for you to check and send, and it includes a message only if you choose to add it.

**Organization licenses.** If your organization gives you a license, activating it sends our license server the license, your device's name or model, and an identifier made for this purpose on your device, so we can count the units in use.

**In-app purchases.** Apple processes purchases and Restore Purchases through the App Store. The app checks with Apple which features you own. We do not receive your name, Apple Account or payment details.

## Your team’s relay

Users host and operate their own team relays. A relay can store messages and delivery records, including device identifiers, team membership, timestamps and read receipts. In an encrypted team, message contents are encrypted, while the relay still handles the information it needs to deliver them. Your relay operator manages its database, logs and backups.

## Data retention and deletion

You can delete locally stored data by removing the app. Track history is deleted automatically after the period you choose in Settings. Copies already sent to teammates, stored on a relay, or logged by an online service have separate retention periods. Contact your team’s relay operator about records and backups on its server.

## This website

getimpactak.com counts visits and App Store button clicks with GoatCounter, a privacy-friendly analytics service. It sets no cookies and stores nothing in your browser. It records the page, the referring site, and your browser type, screen size and country, but not your IP address or anything that identifies you. [GoatCounter's privacy policy](https://www.goatcounter.com/help/privacy)

Google Search Console tells us how often the site appears and is clicked in Google search results. It does not add anything to the site or track visitors.

App Store links on the site carry a campaign tag so Apple can tell us how many downloads came from the site. Apple reports these only as totals.

## Children
ImpacTAK is not directed to children under 13.

## Changes
We'll update this page and its date when this policy changes.

## Contact
Email [support@getimpactak.com](mailto:support@getimpactak.com) with questions about this policy or your data.
