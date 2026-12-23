"""Biến của hồi quy riêng từng đoạn (QĐ-073), dùng chung cho bản dựng trọn (torch) và bản dự báo trực tiếp (numpy)."""

BIEN = ('l5_0', 'l5_1', 'l5_2', 'q50_doi', 'q50_dich', 'e_mu_6', 'e_mu_24', 'e_mu_192', 'e_noi', 'e_g1000', 'e_g3000', 'chung', 'p1_dich',
        'p2_dich', 'q50_gan_dich', 'q10_dich', 'q25_dich', 'q75_dich', 'q90_dich', 'e_hom_qua_dich', 'e_hom_kia_dich', 'e_tuan_truoc_dich')


def bien_doan(c, gio):
    """25 biến của hồi quy riêng từng đoạn, từ các đặc trưng c (đã thay NaN bằng 0; numpy hay torch đều được); gio: giờ của khung (lẻ)."""
    ban = 1. * ((gio >= 6) & (gio < 21))
    cao = 1. * (((gio >= 6.5) & (gio < 9)) | ((gio >= 16) & (gio < 19.5)))
    l = c['l5_2']
    duong = l * (l > 0)
    return [duong, l - duong, c['l5_1'], c['l5_0'], l * ban, l * cao, c['q50_doi'], l * 0 + 1, l * (c['q90_dich'] - c['q10_dich']),
            *(c[t] for t in ('e_mu_6', 'e_mu_24', 'e_mu_192', 'e_noi', 'e_g1000', 'e_g3000')), l * 0 + c['chung'],
            *(c[t] for t in ('p1_dich', 'p2_dich', 'q50_gan_dich', 'q25_dich', 'q75_dich', 'q50_dich', 'e_hom_qua_dich', 'e_hom_kia_dich',
                             'e_tuan_truoc_dich'))]
