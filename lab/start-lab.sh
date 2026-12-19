#!/bin/bash
# Arranca los servicios de prueba y después el agente oficial.
set -e
touch /var/log/secure /var/log/cron
ssh-keygen -A > /dev/null
rm -f /run/rsyslogd.pid /run/crond.pid
/usr/sbin/rsyslogd
/usr/sbin/sshd
/usr/sbin/crond
exec /entrypoint.sh
