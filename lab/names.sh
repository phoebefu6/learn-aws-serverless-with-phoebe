# Run with: source names.sh
# Reads the names AWS gave to your resources, and saves the three that the booking page needs.
STACK=brackenhall-lab
for pair in $(aws cloudformation describe-stacks --stack-name "$STACK" \
  --query "Stacks[0].Outputs[].join('=', [OutputKey, OutputValue])" --output text); do
  export "$pair"
done
printf '{"api": "%s", "client": "%s", "region": "%s"}\n' "$API" "$CLIENT" "${POOL%%_*}" > web/config.json
echo "API is $API"
