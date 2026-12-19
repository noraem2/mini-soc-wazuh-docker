#!/bin/bash
# Estado de los demonios del laboratorio. El contenedor no usa systemd, así que
# se comprueba si el proceso existe.
for daemon in crond sshd rsyslogd; do
  if pgrep -x "$daemon" > /dev/null; then state=active; else state=inactive; fi
  echo "lab-daemon ${daemon} ${state}"
done
