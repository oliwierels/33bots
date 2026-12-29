#!/usr/bin/env bash
#
# Komputer agenta w chmurze: serwer z pulpitem, Chrome i Claude, który działa całą dobę.
# Dla czystego Ubuntu 24.04 lub 22.04 (x86_64, min. 4 GB RAM, zalecane 8 GB). Uruchom jako root:
#   sudo bash komputer-agenta.sh
#
# Skrypt nie zna i nie zapisuje żadnych haseł. Do Google, cyber_Folks i Claude logujesz się sam,
# raz, na pulpicie tego serwera. Pulpit jest dostępny tylko przez Pulpit zdalny Chrome (konto Google
# i PIN), więc w zaporze otwarty zostaje wyłącznie port SSH.
set -euo pipefail

KTO=agent
DOM=/home/$KTO

[ "$(id -u)" = 0 ] || { echo "Uruchom przez sudo albo jako root."; exit 1; }
[ "$(dpkg --print-architecture)" = amd64 ] || { echo "Potrzebny serwer x86_64 (Chrome nie ma wersji dla tej architektury)."; exit 1; }
. /etc/os-release
[ "${ID:-}" = ubuntu ] || { echo "Skrypt jest przygotowany dla Ubuntu, a tu jest: ${PRETTY_NAME:-nieznany system}."; exit 1; }
RAM_MB=$(awk '/MemTotal/{print int($2/1024)}' /proc/meminfo)
[ "$RAM_MB" -ge 3500 ] || { echo "Za mało pamięci: ${RAM_MB} MB. Potrzebne minimum 4 GB."; exit 1; }

export DEBIAN_FRONTEND=noninteractive
echo "== 1/5 Aktualizacja i pulpit (kilka minut)"
apt-get update -q
apt-get upgrade -yq
apt-get install -yq xfce4 xfce4-terminal dbus-x11 xdg-utils curl git ca-certificates \
  fonts-noto-core language-pack-pl ufw unattended-upgrades
timedatectl set-timezone Europe/Warsaw || true

echo "== 2/5 Pamięć zapasowa i zapora"
if [ -z "$(swapon --show --noheadings)" ]; then
  fallocate -l 4G /swapfile && chmod 600 /swapfile && mkswap -q /swapfile && swapon /swapfile
  grep -q '^/swapfile ' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi
for PORT in $(sshd -T 2>/dev/null | awk '$1=="port"{print $2}' | sort -u); do ufw allow "$PORT/tcp" >/dev/null; done
ufw allow OpenSSH >/dev/null
ufw --force enable >/dev/null

echo "== 3/5 Użytkownik $KTO (bez uprawnień administratora)"
id "$KTO" >/dev/null 2>&1 || adduser --disabled-password --gecos 'Agent' "$KTO" >/dev/null

echo "== 4/5 Chrome i Pulpit zdalny Chrome"
KAT=$(mktemp -d); chmod 755 "$KAT"
curl -fsSL -o "$KAT/chrome.deb" https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
curl -fsSL -o "$KAT/pulpit.deb" https://dl.google.com/linux/direct/chrome-remote-desktop_current_amd64.deb
apt-get install -yq "$KAT/chrome.deb" "$KAT/pulpit.deb"
rm -rf "$KAT"
echo 'exec /usr/bin/xfce4-session' > /etc/chrome-remote-desktop-session
systemctl disable --now lightdm.service gdm3.service 2>/dev/null || true

echo "== 5/5 Claude Code"
sudo -u "$KTO" -H bash -c 'curl -fsSL https://claude.ai/install.sh | bash'

install -d -o "$KTO" -g "$KTO" "$DOM/praca" "$DOM/Desktop" "$DOM/.config" "$DOM/.config/autostart"
cat > "$DOM/praca/start.sh" <<'START'
#!/usr/bin/env bash
# Trzyma Claude Remote Control włączony: po zerwaniu sieci albo błędzie startuje ponownie.
export PATH="$HOME/.local/bin:$PATH"
cd "$HOME/praca" || exit 1
while true; do
  claude remote-control --name "Komputer agenta" --spawn same-dir --chrome
  echo "Claude się zatrzymał. Ponowna próba za 20 sekund (Ctrl+C przerywa)."
  sleep 20
done
START
cat > "$DOM/.config/autostart/claude.desktop" <<START
[Desktop Entry]
Type=Application
Name=Claude
Exec=xfce4-terminal --title=Claude --command=$DOM/praca/start.sh
START
cat > "$DOM/Desktop/Claude.desktop" <<START
[Desktop Entry]
Type=Application
Name=Uruchom Claude
Icon=utilities-terminal
Exec=xfce4-terminal --title=Claude --command=$DOM/praca/start.sh
START
chmod 755 "$DOM/praca/start.sh" "$DOM/Desktop/Claude.desktop"
chown "$KTO:$KTO" "$DOM/praca/start.sh" "$DOM/Desktop/Claude.desktop" "$DOM/.config/autostart/claude.desktop"

cat <<KONIEC

GOTOWE. Zostały kroki, które wymagają Twojego logowania:

1. Na swoim komputerze otwórz https://remotedesktop.google.com/headless , przejdź kroki i skopiuj
   polecenie dla systemu "Debian Linux". Tutaj wpisz najpierw:   su - $KTO
   a potem wklej skopiowane polecenie i ustaw PIN.
2. Jako root wpisz:   systemctl enable --now chrome-remote-desktop@$KTO
3. Wejdź na https://remotedesktop.google.com/access (działa też w telefonie). Zobaczysz pulpit serwera.
4. Na pulpicie otwórz terminal, wpisz  claude , zaloguj się przez /login i zaakceptuj folder.
5. W Chrome zainstaluj rozszerzenie "Claude" i zaloguj się do Google (Search Console) i cyber_Folks.
6. Kliknij dwa razy "Uruchom Claude" i odpowiedz "y" na pytania. Od teraz startuje sam.
KONIEC
