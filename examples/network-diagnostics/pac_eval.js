// Ask a PAC file for its decision on each address: node pac_eval.js <file.pac> < urls.json
//
// Reads [{"url","host"}] and an optional client address; writes {"decisions":[...],"dns":[...]}.
// It never resolves a name: the DNS functions return nothing and are listed in "dns", so a
// decision that depends on them can be marked as unsettled. Node's vm module isn't a security
// boundary: run this only on a PAC file your own agency deploys or generated.
"use strict";
const fs = require("fs");
const vm = require("vm");

const input = JSON.parse(fs.readFileSync(0, "utf8"));
const code = fs.readFileSync(process.argv[2], "utf8");
const dns = [];
const isIp = (s) => /^\d{1,3}(\.\d{1,3}){3}$/.test(s);
const number = (ip) => ip.split(".").reduce((n, part) => ((n << 8) | Number(part)) >>> 0, 0);
const lookup = (name) => (host) => {
  if (isIp(host)) return host;
  dns.push(`${name}(${host})`);
  return null;
};
const unsupported = (name) => () => { throw new Error(`${name} depends on the clock; test this PAC file by hand`); };

const scope = {
  isPlainHostName: (h) => !h.includes("."),
  dnsDomainIs: (h, d) => h.toLowerCase().endsWith(d.toLowerCase()),
  localHostOrDomainIs: (h, d) => h === d || (!h.includes(".") && d.startsWith(h + ".")),
  dnsDomainLevels: (h) => h.split(".").length - 1,
  shExpMatch: (s, p) =>
    new RegExp("^" + p.replace(/[.+^${}()|[\]\\]/g, "\\$&").replace(/\*/g, ".*").replace(/\?/g, ".") + "$").test(s),
  isResolvable: (h) => lookup("isResolvable")(h) !== null,
  dnsResolve: lookup("dnsResolve"),
  isInNet: (h, net, mask) => {
    const ip = lookup("isInNet")(h);
    return ip !== null && ((number(ip) & number(mask)) >>> 0) === ((number(net) & number(mask)) >>> 0);
  },
  myIpAddress: () => input.client || (dns.push("myIpAddress()"), "127.0.0.1"),
  weekdayRange: unsupported("weekdayRange"),
  dateRange: unsupported("dateRange"),
  timeRange: unsupported("timeRange"),
  alert: () => {},
};
vm.createContext(scope);
vm.runInContext(code, scope, { timeout: 5000 });
if (typeof scope.FindProxyForURL !== "function") throw new Error("the file defines no FindProxyForURL function");
const decisions = input.addresses.map(({ url, host }) => {
  const before = dns.length;
  scope.__url = url;
  scope.__host = host;
  try {
    const decision = String(vm.runInContext("FindProxyForURL(__url, __host)", scope, { timeout: 1000 }) || "DIRECT");
    return { host, decision, unsettled: dns.length > before };
  } catch (error) {
    return { host, decision: null, error: String(error.message || error) };
  }
});
process.stdout.write(JSON.stringify({ decisions, dns: [...new Set(dns)] }));
