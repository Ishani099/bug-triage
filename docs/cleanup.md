# Cleanup

The online endpoint uses credit for as long as it exists. After the evidence is captured:

```bash
az ml online-endpoint delete -n bug-triage-ishani099 -g bug-triage -w bug-triage-ml --yes
```

When everything, including the video, is finished, delete the whole group (this removes the workspace, the AI resource and the identity):

```bash
az group delete -n bug-triage --yes
```

Check **All resources** is empty and look at Cost analysis the next day.
