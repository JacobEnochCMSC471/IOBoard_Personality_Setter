# IOBoard_Personality_Setter
A program made for Novatec that is used for quickly setting/reading/verifying IO board firmware versions that also allows a user to set a new "personality" on the board via Modbus using modpoll by proconX and underlying shell scripts. 

* User can set modpoll settings via combo boxes, spin box or text box for various needed fields.
* All modpoll-activating buttons are disabled until a correct filepath for modpoll.exe is established.
* User can test or "ping" the device by doing a single register read on the personality register (1304). 
* Connection test can determine between good connection that times out and a failed connection due to incorrect wiring or settings.
* User can read current board personality, firmware version and write a new personality to the board.
* User can save and load a preset to save time with setup prior to reading/writing.
* Future features include updated graphics, favicon inclusion, ~~settings saving and loading pre-sets to save time.~~ Will expand with personality development.
