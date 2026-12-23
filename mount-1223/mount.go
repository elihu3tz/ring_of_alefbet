package mount

type Bytes = []byte

type Repo struct {
	Namespace Bytes
	Name      Bytes
}

type MountPoint struct {
	Repo   Repo
	Target Bytes
	Status Bytes
}

func (r Repo) Mount() MountPoint {
	return MountPoint{
		Repo:   r,
		Target: Bytes(".els"),
		Status: Bytes("NOT(executed)"),
	}
}

var ns = Bytes("elihu3tz")

var Stations = [...]Repo{
	{Namespace: ns, Name: Bytes("foldo1")},
	{Namespace: ns, Name: Bytes("ring-of-ma")},
	{Namespace: ns, Name: Bytes("ring_of_alefbet")},
}

var MountingPoints = [...]MountPoint{
	Stations[0].Mount(),
	Stations[1].Mount(),
	Stations[2].Mount(),
}

var Entry = struct {
	Missing [2]Bytes
	Regex   Bytes
	Matched [2]Bytes
}{
	Missing: [2]Bytes{Bytes("hush-lib"), Bytes("huch-core")},
	Regex:   Bytes(`^h(a|u)(s|b|c)h?[-.](git)?(lib|core)$`),
	Matched: [2]Bytes{Bytes("hash-core"), Bytes("hub.gitlib")},
}

var Execution = struct {
	Namespace   Bytes
	Repo        Bytes
	RunnerLabel Bytes
	Push        bool
	Status      Bytes
}{
	Namespace:   ns,
	Repo:        Bytes("chunkic"),
	RunnerLabel: Bytes("els"),
	Push:        false,
	Status:      Bytes("NOT(executed)"),
}
