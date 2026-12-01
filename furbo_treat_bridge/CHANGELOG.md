# Changelog

## 0.3.1

- Security: the treat API now listens on 127.0.0.1 only (new
  `listen_on_network` option to open it to your network). The generated API
  token is printed only when it's first made (new `show_api_token` option);
  a short custom token gets a warning; the email address is masked in the
  log; the state file is owner-only from the moment it's written.
- A treat that went out is always counted and reported, even if its photos
  or the count can't be saved.
- A multi-treat request that fails part way reports the treats that did go
  out.
- If Furbo is unreachable when the daily session needs renewing, the bridge
  keeps retrying in the background.

## 0.3.0

- Photos can be taken at any of up to 5 moments after a toss (the
  integration offers 1, 2 and 3 seconds). Video runs only as long as the
  latest one needs.
- Photo capture fixes: never built on the camera's small preview frame,
  never from frames left over from the previous toss, and decodable when a
  keyframe lacks its SPS/PPS headers. A photo problem can't fail a toss.

## 0.2.0

- Treat photos: with photos on, each toss returns two photos, 1 and 2 seconds
  after the treat leaves. Video starts just before the toss and stops after.
  A photo problem never stops a treat.
- Each toss reports the moment it left, so double and triple launches are
  timed from the treat rather than from when the photos were ready.
- Adds ffmpeg to the image.

## 0.1.0

- First release: Furbo sign-in with emailed verification code (entered once),
  treat toss and treat sound over the camera's P2P link, a daily limit and a
  minimum interval between treats.
