"""Small aggregate reports. Exclude filenames, extracted text and document IDs."""
def audit_note(df,selected,actual):
    count=int(df.dropped.sum())
    prefix='Slider changed. Run the audit again to apply it. ' if actual!=selected else ''
    if not count:
        return prefix+'No records lost a view in this draw. Affected coverage is undefined. Try a higher loss probability.'
    hits=int(df.loc[df.dropped,'certified'].sum())
    return prefix+f'{hits} of {count} affected records were certified. A missing certificate leaves the outcome unresolved.'

def summary(res,audit,probability):
    lines=['# BARG-CC document run','',f"Selected K **{res['best_k']}** from {res['k_min']}–{res['k_max']}.",
           f"{len(res['details'])} assigned, {len(res['excluded'])} excluded.",
           f"Profile {res['profile']} · seed {res['seed']} · κ {res['kappa']:.6g} · row normalization {res['row_normalized']}.",
           '', '## One-refit audit','']
    if audit is None:
        lines.append('No completed audit for this run.')
    else:
        lines.extend([f"Dropout probability {probability:.0%}. Overall coverage {audit.certified.mean():.1%}.",
                      audit_note(audit,probability,probability)])
    lines.extend(['','The results describe this collection. They do not establish semantic accuracy or global optimality.'])
    return '\n\n'.join(x for x in lines if x)+'\n'
