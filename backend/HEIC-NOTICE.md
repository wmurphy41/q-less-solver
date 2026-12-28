# HEIC decoding

This API image uses the unmodified pi-heif 1.3.0 binary wheel, including dynamically
linked libheif 1.21.2 and libde265 1.0.16. The wheel identifies its binary license
as LGPLv3. Its bundled links refer to older releases. Use the matching sources
included in /usr/src/heic, including the pi-heif libheif/build_libs.py recipe
(PH_LIGHT_ACTION=1). See the upstream Linux wheel workflow at
https://github.com/bigcat88/pillow_heif/blob/v1.3.0/.github/workflows/wheels-pi_heif.yml.

The original notices remain under /usr/local/lib/python3.13/site-packages in
pi_heif-1.3.0.dist-info/licenses and in the source archives. Full license texts
are in /usr/share/common-licenses/LGPL-3 and /usr/share/common-licenses/GPL-3.
The libraries come without warranty. You may modify and replace them, including
by mounting compatible builds at the corresponding pi_heif.libs filenames, and
reverse engineer for debugging such modifications.
