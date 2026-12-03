"""A four-line module, so `compileall` has something to chew on."""


def parse(line):
    key, _, value = line.partition("=")
    return key.strip(), value.strip()
