# cf-ip-picker

Test Cloudflare IPs and rank them by latency, so you can pick the fastest
one for your self-use node.

## Why

If you run a node through Cloudflare (for example a VLESS deployment on
Cloudflare Pages, like [edgetunnel](https://github.com/cmliu/edgetunnel)),
the Cloudflare IP you connect to makes a real difference to speed.
Cloudflare IPs are anycast, so the fastest one depends on where you are —
this tool measures it instead of guessing.

## Usage

```bash
python3 cf_ip_picker.py               # test the built-in IP list
python3 cf_ip_picker.py --top 5       # show only the fastest 5
python3 cf_ip_picker.py --ips ips.txt # test IPs from your own file
python3 cf_ip_picker.py --out fast.txt  # save the fastest IPs to a file
```

Then put the fastest IP in v2rayN / Clash / sing-box as the server address
(or add it to your hosts file) and compare speeds.

## Example output

Real run, 2026-12-06, 30 IPs tested on port 443:

```
rank  ip                latency
   1  104.28.1.1           0.2 ms
   2  104.25.1.1           0.4 ms
   3  104.28.0.1           0.4 ms
   4  104.25.0.1           0.6 ms
   5  104.27.1.1           0.7 ms
   6  172.67.20.1          0.7 ms
   7  104.26.0.1           1.4 ms
   8  104.26.1.1           1.5 ms
   9  172.67.10.1          1.5 ms
  10  104.27.0.1           1.5 ms
```

Your numbers will differ — latency depends on where you run it from and
your network at the time. The point is the ranking: re-run it from your
own machine and take the top few for your node.

## License

MIT — see [LICENSE](LICENSE).

## Notes

- Standard library only. No dependencies, no API keys, no accounts.
- It only opens a TCP connection to port 443 and measures the time —
  it sends no data and logs nothing.
- Latency changes with network conditions; re-run it when your node feels slow.
