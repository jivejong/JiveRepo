package main

import (
	"encoding/json/jsontext"
	"encoding/json/v2"
	"errors"
	"fmt"
	"math"
	"net/http"
	"regexp"
	"slices"
	"strconv"
	"uuid"

	"klingon/db"
)

const (
	minThreat, maxThreat = 1, 10
	// The first and last second of years 1 to 9999, the range BigQuery timestamps can hold.
	minBattleEpoch, maxBattleEpoch = -62135596800, 253402300799
)

var (
	honorStatuses = []string{"GLORIOUS", "CONTESTED", "DISHONORED"}
	klingonID     = regexp.MustCompile(`^KLG-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$`)
)

// wholeNumber accepts 7 or "7", as the reference service does, and rejects decimals.
type wholeNumber int64

func (n *wholeNumber) UnmarshalJSON(raw []byte) error {
	text := string(raw)
	if unquoted, err := strconv.Unquote(text); err == nil {
		text = unquoted
	}
	value, err := strconv.ParseInt(text, 10, 64)
	if err != nil {
		return fmt.Errorf("%s is not a whole number", raw)
	}
	*n = wholeNumber(value)
	return nil
}

type changeFields struct {
	ThreatRating *wholeNumber `json:"threat_rating"`
	HonorStatus  *string      `json:"honor_status"`
	BattleEpoch  *wholeNumber `json:"battle_epoch"`
}

type logFields struct {
	ID        *string `json:"id"`
	Sector    *string `json:"sector"`
	HouseName *string `json:"house_name"`
	changeFields
}

// logChanges holds the mutable fields; nil means the field is left as it is.
type logChanges struct {
	ThreatRating *int32  `json:"threat_rating,omitzero"`
	HonorStatus  *string `json:"honor_status,omitzero"`
	BattleEpoch  *int64  `json:"battle_epoch,omitzero"`
}

func (c logChanges) isComplete() bool {
	return c.ThreatRating != nil && c.HonorStatus != nil && c.BattleEpoch != nil
}

func (f changeFields) changes() (logChanges, error) {
	var changes logChanges
	if f.ThreatRating != nil {
		if *f.ThreatRating < minThreat || *f.ThreatRating > maxThreat {
			return changes, fmt.Errorf("threat_rating must be a whole number from %d to %d", minThreat, maxThreat)
		}
		rating := int32(*f.ThreatRating)
		changes.ThreatRating = &rating
	}
	if f.HonorStatus != nil {
		if !slices.Contains(honorStatuses, *f.HonorStatus) {
			return changes, fmt.Errorf("honor_status must be one of %v", honorStatuses)
		}
		changes.HonorStatus = f.HonorStatus
	}
	if f.BattleEpoch != nil {
		if *f.BattleEpoch < minBattleEpoch || *f.BattleEpoch > maxBattleEpoch {
			return changes, errors.New("battle_epoch must be a Unix time in years 1 to 9999")
		}
		changes.BattleEpoch = (*int64)(f.BattleEpoch)
	}
	return changes, nil
}

func (f logFields) newLog() (db.InsertLogParams, error) {
	var none db.InsertLogParams
	if f.Sector == nil || *f.Sector == "" || f.HouseName == nil || *f.HouseName == "" {
		return none, errors.New("sector and house_name must be non-empty text")
	}
	changes, err := f.changes()
	if err != nil {
		return none, err
	}
	if !changes.isComplete() {
		return none, errors.New("threat_rating, honor_status and battle_epoch are required")
	}
	id := "KLG-" + uuid.New().String()
	if f.ID != nil {
		id = *f.ID
	}
	if !klingonID.MatchString(id) {
		return none, errors.New("id must be KLG- followed by a lowercase UUID")
	}
	return db.InsertLogParams{
		ID:           id,
		Sector:       *f.Sector,
		ThreatRating: *changes.ThreatRating,
		HouseName:    *f.HouseName,
		HonorStatus:  *changes.HonorStatus,
		BattleEpoch:  *changes.BattleEpoch,
	}, nil
}

// decodeStrict reads one JSON object, refusing unknown fields and explicit nulls.
func decodeStrict(text []byte, target any) error {
	var fields map[string]jsontext.Value
	if err := json.Unmarshal(text, &fields); err != nil {
		return err
	}
	if fields == nil {
		return errors.New("expected a JSON object")
	}
	for name, value := range fields {
		if value.Kind() == 'n' {
			return fmt.Errorf("%s must not be null", name)
		}
	}
	return json.Unmarshal(text, target, json.RejectUnknownMembers(true))
}

func invalidRequest(cause error) error {
	return newProblem(http.StatusUnprocessableEntity, "request body is invalid: %v", cause)
}

func parseNewLog(body []byte) (db.InsertLogParams, error) {
	var fields logFields
	if err := decodeStrict(body, &fields); err != nil {
		return db.InsertLogParams{}, invalidRequest(err)
	}
	newLog, err := fields.newLog()
	if err != nil {
		return newLog, invalidRequest(err)
	}
	return newLog, nil
}

func parsePatch(body []byte) (int32, logChanges, error) {
	var request struct {
		Version *wholeNumber `json:"version"`
		changeFields
	}
	if err := decodeStrict(body, &request); err != nil {
		return 0, logChanges{}, invalidRequest(err)
	}
	version, err := positiveVersion(request.Version)
	if err != nil {
		return 0, logChanges{}, err
	}
	changes, err := request.changes()
	if err != nil {
		return 0, logChanges{}, invalidRequest(err)
	}
	if changes == (logChanges{}) {
		return 0, changes, invalidRequest(errors.New("an update needs at least one mutable field"))
	}
	return version, changes, nil
}

func parseVersioned(body []byte) (int32, error) {
	var request struct {
		Version *wholeNumber `json:"version"`
	}
	if err := decodeStrict(body, &request); err != nil {
		return 0, invalidRequest(err)
	}
	return positiveVersion(request.Version)
}

func positiveVersion(version *wholeNumber) (int32, error) {
	if version == nil || *version < 1 || *version > math.MaxInt32 {
		return 0, invalidRequest(errors.New("version must be a positive integer"))
	}
	return int32(*version), nil
}

func parseLogID(raw string) (string, error) {
	if !klingonID.MatchString(raw) {
		return "", logNotFound(raw)
	}
	return raw, nil
}
