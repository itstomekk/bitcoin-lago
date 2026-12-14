/*
  SITE SETTINGS: the only file a non-developer needs to edit to switch placeholder links on.
  Fill a value and the matching button on both pages becomes live and its
  "Placeholder" badge disappears. Leave "" to keep the placeholder.
    whatsapp     : (leave EMPTY) the group invite link is never published; it is sent to people who leave a contact in the Join form
    signupUrl    : endpoint of the signup Worker that stores the Join form contacts
    facebook     : full Facebook page URL
    email        : contact email address (plain address, no "mailto:")
    tourBooking  : booking link or page for VIP tours (ask Tomek before using cal.com/itstomekk)
    expatContact : link or "mailto:" address for the newcomers contact
    whatsappNumber : Bitcoin Lago's WhatsApp number in international format, e.g. "50212345678".
                   The "Tell us what you need" form opens a chat with this number.
*/
window.LBC_CONFIG = {
  whatsapp: "",
  facebook: "",
  email: "lago_bitcoin_atitlan@proton.me",
  tourBooking: "",
  expatContact: "",
  whatsappNumber: "",
  signupUrl: "https://lago-signup.kolotom.workers.dev/subscribe"
};
