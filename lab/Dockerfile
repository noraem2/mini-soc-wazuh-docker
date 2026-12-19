# Agente oficial de Wazuh con servicios de prueba: sshd, cron y rsyslog.
FROM wazuh/wazuh-agent:5.0.0

RUN dnf install -y --setopt=install_weak_deps=0 openssh-server openssh-clients cronie rsyslog \
    && dnf clean all \
    && rm -f /etc/ssh/ssh_host_*

COPY ossec-lab.conf /tmp/ossec-lab.conf
# La imagen guarda una copia de etc que restaura si el volumen está vacío.
RUN for f in /var/ossec/etc/ossec.conf /var/ossec/data_tmp/permanent/var/ossec/etc/ossec.conf; do \
      if [ -f "$f" ]; then cat /tmp/ossec-lab.conf >> "$f"; fi; done \
    && rm /tmp/ossec-lab.conf \
    && mkdir -p /opt/lab/config /run/sshd /etc/ssh/sshd_config.d \
    && echo 'PasswordAuthentication yes' > /etc/ssh/sshd_config.d/00-lab.conf \
    && echo 'modo=normal' > /opt/lab/config/app.conf \
    && printf '* * * * * root /usr/bin/true\n' > /etc/cron.d/lab && chmod 644 /etc/cron.d/lab

COPY rsyslog.conf /etc/rsyslog.conf
COPY --chmod=755 check-daemons.sh /usr/local/bin/check-daemons.sh
COPY --chmod=755 start-lab.sh /usr/local/bin/start-lab.sh

ENTRYPOINT ["/usr/local/bin/tini", "--", "/usr/local/bin/start-lab.sh"]
