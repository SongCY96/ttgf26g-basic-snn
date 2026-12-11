"""Integer model of a streamed four-neuron spiking layer."""

THRESHOLD = 64


def convolution(window):
    if len(window) != 9:
        raise ValueError("a window needs nine pixel–weight pairs")
    return sum(pixel * weight for pixel, weight in window)


def neuron_step(membrane, current):
    """Return the post-update membrane and the spike bit."""
    integrated = membrane // 2 + current
    if integrated >= THRESHOLD:
        return 0, 1
    return max(0, integrated), 0


def max_pool(spikes):
    if len(spikes) != 4:
        raise ValueError("a pool needs four spike bits")
    return max(spikes)


class StreamReference:
    """Batch accepted samples and schedule visible results by clock edge."""

    def __init__(self):
        self.edge = 0
        self.reset()

    def reset(self):
        self.window = []
        self.spikes = []
        self.membranes = [0] * 4
        self.neuron_updates = {}
        self.pool_updates = {}
        self.neuron_word = 0
        self.pool_word = 0

    def step(self, pixel, weight, valid, enabled, reset):
        self.edge += 1
        if reset:
            self.reset()
            return 0, 0, False, False

        if valid and enabled:
            self.window.append((pixel, weight))
            if len(self.window) == 9:
                position = len(self.spikes)
                membrane, spike = neuron_step(
                    self.membranes[position], convolution(self.window)
                )
                self.membranes[position] = membrane
                self.neuron_updates[self.edge + 2] = (spike << 8) | membrane
                self.window.clear()
                self.spikes.append(spike)
                if len(self.spikes) == 4:
                    self.pool_updates[self.edge + 3] = max_pool(self.spikes)
                    self.spikes.clear()

        neuron_done = self.edge in self.neuron_updates
        pool_done = self.edge in self.pool_updates
        self.neuron_word = self.neuron_updates.pop(self.edge, self.neuron_word)
        self.pool_word = self.pool_updates.pop(self.edge, self.pool_word)
        return self.neuron_word, self.pool_word, neuron_done, pool_done
