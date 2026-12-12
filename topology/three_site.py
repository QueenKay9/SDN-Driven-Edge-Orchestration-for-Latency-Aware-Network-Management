"""Three-site Mininet topology with a triangular, redundant switch fabric."""

from mininet.topo import Topo


class ThreeSiteTopo(Topo):
    """Connect three site hosts to three switches with two paths per pair."""

    def build(self):
        switches = {
            site: self.addSwitch(f"s{site}")
            for site in range(1, 4)
        }

        for site, switch in switches.items():
            host = self.addHost(f"h{site}", ip=f"10.0.{site}.10/24")
            self.addLink(host, switch, bw=100)

        self.addLink(switches[1], switches[2], bw=100, delay="2ms")
        self.addLink(switches[2], switches[3], bw=100, delay="2ms")
        self.addLink(switches[3], switches[1], bw=100, delay="2ms")


topos = {"three_site": ThreeSiteTopo}
